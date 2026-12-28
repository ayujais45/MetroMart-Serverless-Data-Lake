import argparse, json
from pyspark.sql import SparkSession, Window, functions as F

ap = argparse.ArgumentParser()
ap.add_argument('--in_path', default='lake/validated')
ap.add_argument('--out_path', default='lake')
a, _ = ap.parse_known_args()
spark = SparkSession.builder.appName('metromart-curate').config('spark.sql.session.timeZone', 'UTC').getOrCreate()

def ts(c):   # two source formats -> one UTC timestamp
    return F.coalesce(F.to_timestamp(c, "yyyy-MM-dd'T'HH:mm:ss'Z'"), F.to_timestamp(c, 'dd/MM/yyyy HH:mm'))
def up(c): return F.upper(F.trim(c))
def money(c): return F.col(c).cast('decimal(12,2)')
def bad(cond, code): return F.when(F.coalesce(cond, F.lit(True)), code)   # null fails the rule

metrics = []
def process(src, key, std, rules, partition=True):
    raw = spark.read.option('header', True).csv(f'{a.in_path}/source={src}/*/*.csv')
    df = std(raw)
    checks = [bad(F.col(key).isNull(), 'MISSING_KEY')] + [bad(~c, code) for c, code in rules]
    df = df.withColumn('reason', F.coalesce(*checks, F.lit(None))).cache()
    rejected = df.filter('reason is not null')
    valid = df.filter('reason is null').drop('reason')
    # winner: latest event time, then a hash of the whole row (deterministic tie-break)
    order = ([F.col('event_ts').desc()] if partition else []) + [F.sha2(F.to_json(F.struct(*valid.columns)), 256)]
    ranked = valid.withColumn('rn', F.row_number().over(Window.partitionBy(key).orderBy(*order)))
    good = ranked.filter('rn = 1').drop('rn')
    w = good.write.mode('overwrite').option('compression', 'snappy')
    if partition:
        good = good.withColumn('event_date', F.to_date('event_ts'))
        w = good.repartition('event_date').write.mode('overwrite').option('compression', 'snappy').partitionBy('event_date')
    w.parquet(f'{a.out_path}/curated/{src}')
    rejected.write.mode('overwrite').json(f'{a.out_path}/quarantine_transform/{src}')
    m = dict(source=src, input=df.count(), accepted=good.count(), rejected=rejected.count(),
             duplicates=ranked.filter('rn > 1').count())
    assert m['input'] == m['accepted'] + m['rejected'] + m['duplicates']
    m['reasons'] = {r['reason']: r['count'] for r in rejected.groupBy('reason').count().collect()}
    metrics.append(m)

process('orders', 'order_id', lambda d: d
    .withColumn('event_ts', ts('order_timestamp')).drop('order_timestamp')
    .withColumn('channel', F.when(up('channel').isin('MOBILE', 'MOBILE_APP'), 'MOBILE_APP')
        .when(up('channel').isin('STORE', 'IN-STORE'), 'STORE').otherwise(up('channel')))
    .withColumn('order_status', up('order_status'))
    .withColumn('quantity', F.col('quantity').cast('int'))
    .withColumn('unit_price', money('unit_price')).withColumn('discount', money('discount'))
    .withColumn('gross_amount', (F.col('quantity') * F.col('unit_price')).cast('decimal(14,2)'))
    .withColumn('net_amount', (F.col('gross_amount') - F.col('discount')).cast('decimal(14,2)')),
    [(F.col('customer_id').isNotNull() & F.col('product_id').isNotNull(), 'MISSING_FIELD'),
     (F.col('event_ts').isNotNull(), 'INVALID_TIMESTAMP'),
     (F.col('channel').isin('WEB', 'MOBILE_APP', 'STORE'), 'INVALID_CHANNEL'),
     (F.col('order_status').isin('PLACED', 'DELIVERED', 'CANCELLED'), 'INVALID_STATUS'),
     (F.col('quantity') > 0, 'NON_POSITIVE_QUANTITY'),
     ((F.col('unit_price') >= 0) & (F.col('discount') >= 0) & (F.col('net_amount') >= 0), 'NEGATIVE_AMOUNT')])

process('payments', 'payment_id', lambda d: d
    .withColumn('event_ts', ts('payment_timestamp')).drop('payment_timestamp')
    .withColumn('payment_status', up('payment_status')).withColumn('payment_method', up('payment_method'))
    .withColumn('payment_amount', money('payment_amount')),
    [(F.col('order_id').isNotNull(), 'MISSING_FIELD'), (F.col('event_ts').isNotNull(), 'INVALID_TIMESTAMP'),
     (F.col('payment_status').isin('SUCCESS', 'FAILED'), 'INVALID_STATUS'),
     (F.col('payment_amount') >= 0, 'NEGATIVE_AMOUNT')])

process('inventory', 'event_id', lambda d: d
    .withColumn('event_ts', ts('event_timestamp')).drop('event_timestamp')
    .withColumn('event_type', up('event_type')).withColumn('stock_change', F.col('stock_change').cast('int')),
    [(F.col('product_id').isNotNull() & F.col('location_id').isNotNull() & F.col('stock_change').isNotNull(), 'MISSING_FIELD'),
     (F.col('event_ts').isNotNull(), 'INVALID_TIMESTAMP'), (F.col('event_type') == 'ADJUST', 'INVALID_TYPE')])

process('delivery', 'event_id', lambda d: d
    .withColumn('event_ts', ts('event_timestamp')).drop('event_timestamp')
    .withColumn('delivery_status', up('delivery_status')),
    [(F.col('order_id').isNotNull() & F.col('location_id').isNotNull(), 'MISSING_FIELD'),
     (F.col('event_ts').isNotNull(), 'INVALID_TIMESTAMP'),
     (F.col('delivery_status') == 'DISPATCHED', 'INVALID_STATUS')])

process('customers', 'customer_id', lambda d: d.drop('email'),
    [(F.col('city').isNotNull() & F.col('customer_segment').isNotNull(), 'MISSING_FIELD')], partition=False)

with open('metrics.json', 'w') as f: json.dump(metrics, f)
