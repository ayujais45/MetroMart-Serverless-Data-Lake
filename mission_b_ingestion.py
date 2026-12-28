import csv,json,random,hashlib,sqlite3,os,shutil,uuid
from datetime import datetime,timedelta,timezone
random.seed(7); shutil.rmtree('lake',True); os.makedirs('src'); os.makedirs('lake')
base=datetime(2026,12,1,tzinfo=timezone.utc); iso=lambda t:t.strftime('%Y-%m-%dT%H:%M:%SZ')
def t(): return base+timedelta(seconds=random.randrange(86400*7))
def bad(rows,key,tkey,n):
    idx=random.sample(range(len(rows)),2*n)
    for i in idx[:n]: rows[i][key]=''
    for i in idx[n:]: rows[i][tkey]='31-13-2026 99:99'
    return rows
N=20000
data={
'orders':('order_id','order_timestamp',[dict(order_id=f'O{i:06}',customer_id=f'C{random.randrange(2000):05}',product_id=f'P{random.randrange(200):04}',channel=random.choice(['web','Web ','Mobile','mobile_app','STORE','in-store']),order_timestamp=iso(t()),quantity=random.randint(1,5),unit_price=random.randint(50,2000),discount=random.randint(0,20),order_status=random.choice(['PLACED','placed','Delivered','CANCELLED'])) for i in range(N)],40),
'payments':('payment_id','payment_timestamp',[dict(payment_id=f'PY{i:06}',order_id=f'O{i:06}',payment_timestamp=t().strftime('%d/%m/%Y %H:%M'),payment_amount=random.randint(50,5000),payment_status='SUCCESS',payment_method=random.choice(['UPI','CARD','COD'])) for i in range(19000)],25),
'inventory':('event_id','event_timestamp',[dict(event_id=f'INV{i:06}',product_id=f'P{random.randrange(200):04}',event_timestamp=iso(t()),location_id=f'L{random.randrange(20):02}',stock_change=random.randint(-9,9),event_type='ADJUST') for i in range(3000)],10),
'delivery':('event_id','event_timestamp',[dict(event_id=f'DEL{i:06}',order_id=f'O{i:06}',event_timestamp=iso(t()),delivery_status='DISPATCHED',location_id=f'L{random.randrange(20):02}') for i in range(3000)],10),
'customers':('customer_id',None,[dict(customer_id=f'C{i:05}',city=random.choice(['Hyderabad','Pune','Chennai']),customer_segment=random.choice(['new','regular']),email=f'user{i}@example.com') for i in range(2000)],0)}
db=sqlite3.connect('state.db')
db.executescript('create table ledger(run_id,source,object_key,arrival,sha256,state,input int,accepted int,quarantined int);create table seen(event_id primary key,late int);create table quarantine(event_id,reason);create table ckpt(shard primary key,off int)')
def valid_ts(s):
    for f in ('%Y-%m-%dT%H:%M:%SZ','%d/%m/%Y %H:%M'):
        try: datetime.strptime(s,f); return True
        except (ValueError,TypeError): pass
    return False
def ingest(src,path,key,tkey,day):
    h=hashlib.sha256(open(path,'rb').read()).hexdigest(); run=uuid.uuid4().hex[:8]
    name=os.path.basename(path); obj=f'raw/source={src}/ingest_date={day}/{run}_{name}'
    os.makedirs(os.path.dirname('lake/'+obj),exist_ok=True); shutil.copy(path,'lake/'+obj)
    rows=list(csv.DictReader(open(path)))
    if db.execute("select 1 from ledger where source=? and sha256=? and state='PROCESSED'",(src,h)).fetchone():
        state,a,q='SKIPPED_DUPLICATE',0,0
    else:
        good=[];rej=[]
        for r in rows:
            why='MISSING_ID' if not r[key] else 'INVALID_TIMESTAMP' if tkey and not valid_ts(r[tkey]) else None
            (rej if why else good).append(dict(r,reason=why) if why else r)
        for zone,part in (('validated',good),('quarantine',rej)):
            if part:
                p=f'lake/{zone}/source={src}/ingest_date={day}';os.makedirs(p,exist_ok=True)
                w=csv.DictWriter(open(f'{p}/{run}.csv','w'),part[0].keys());w.writeheader();w.writerows(part)
        state,a,q='PROCESSED',len(good),len(rej)
    db.execute('insert into ledger values(?,?,?,?,?,?,?,?,?)',(run,src,obj,iso(datetime.now(timezone.utc)),h,state,len(rows),a,q));db.commit()
for s,(k,tk,rows,n) in data.items():
    if n: bad(rows,k,tk,n)
    if s in('orders','payments'):
        clean=[r for r in rows if r[k] and r[tk]!='31-13-2026 99:99']
        pick=random.sample(clean,260)
        if s=='orders':
            for r in pick[:30]: r['quantity']=-1
            for r in pick[30:45]: r['unit_price']=-10
            for r in pick[45:60]: r['order_status']='??'
        else:
            for r in pick[:30]: r['payment_amount']=-5
        rows+=[dict(r) for r in pick[60:]]
    p=f'src/{s}.csv';w=csv.DictWriter(open(p,'w',newline=''),rows[0].keys());w.writeheader();w.writerows(rows);del w
import gc;gc.collect()
for s,(k,tk,*_) in data.items(): ingest(s,f'src/{s}.csv',k,tk,'2026-12-28')
ingest('orders','src/orders.csv','order_id','order_timestamp','2026-12-28')
# stream
lines=[];expl=0
for i in range(6000):
    et=base+timedelta(seconds=i*10); lag=random.randint(20,120) if random.random()>.03 else random.randint(1000,7200)
    e=dict(event_id=f'EV{i:06}',event_type=random.choice(['order_created','payment_received']),event_time=iso(et),ingestion_time=iso(et+timedelta(seconds=lag)),payload={'order_id':f'O{i:06}'})
    lines.append(json.dumps(e))
for i,kind in enumerate(['json']*15+['id']*15+['ts']*15+['type']*15):
    j=i*97+5
    e=json.loads(lines[j])
    if kind=='json': lines[j]=lines[j][:25]; continue
    if kind=='id': e['event_id']=''
    if kind=='ts': e['event_time']='not-a-date'
    if kind=='type': e['event_type']='mystery'
    lines[j]=json.dumps(e)
lines+=random.sample(lines[:3000],200)
open('src/stream_events.json','w').write('\n'.join(lines))
sobj='raw/source=stream/ingest_date=2026-12-28/stream_events.json';os.makedirs(os.path.dirname('lake/'+sobj),exist_ok=True);shutil.copy('src/stream_events.json','lake/'+sobj);sarr=iso(datetime.now(timezone.utc))
dups=0
def consume(stop=None,batch=500):
    global dups
    row=db.execute('select off from ckpt where shard=0').fetchone(); start=row[0] if row else 0
    for b in range(start,len(lines),batch):
        for ln in lines[b:b+batch]:
            eid=None
            try:
                e=json.loads(ln); eid=e.get('event_id')
                why='MISSING_ID' if not eid else 'INVALID_TIMESTAMP' if not(valid_ts(e.get('event_time'))and valid_ts(e.get('ingestion_time'))) else 'UNKNOWN_EVENT_TYPE' if e.get('event_type') not in('order_created','payment_received') else None
            except json.JSONDecodeError: why='MALFORMED_JSON'
            if why: db.execute('insert into quarantine values(?,?)',(eid,why));continue
            f=lambda s:datetime.strptime(s,'%Y-%m-%dT%H:%M:%SZ')
            late=(f(e['ingestion_time'])-f(e['event_time'])).total_seconds()>900
            if db.execute('insert or ignore into seen values(?,?)',(eid,int(late))).rowcount==0: dups+=1
        if stop is not None and b>=stop:
            db.rollback(); return b
        db.execute('insert or replace into ckpt values(0,?)',(min(b+batch,len(lines)),));db.commit()
crash=consume(stop=2500); resumed=db.execute('select off from ckpt').fetchone()[0]; consume()
one=lambda q:db.execute(q).fetchone()[0]
res=dict(ledger=db.execute('select source,state,input,accepted,quarantined,substr(sha256,1,10),run_id,object_key from ledger').fetchall(),
 total=len(lines),accepted=one('select count(*) from seen'),late=one('select sum(late) from seen'),dups=dups,
 reasons=db.execute('select reason,count(*) from quarantine group by 1').fetchall(),resumed=resumed)
q=sum(c for _,c in res['reasons'])
db.execute('insert into ledger values(?,?,?,?,?,?,?,?,?)',(uuid.uuid4().hex[:8],'stream',sobj,sarr,hashlib.sha256(open('lake/'+sobj,'rb').read()).hexdigest(),'PROCESSED',len(lines),res['accepted'],q));db.commit()
res['ledger']=db.execute('select source,state,input,accepted,quarantined,substr(sha256,1,10),run_id,object_key,arrival from ledger').fetchall()
assert res['accepted']+q+dups==len(lines)
consume(); res['after_replay']=one('select count(*) from seen')
json.dump(res,open('res.json','w'))
print({k:v for k,v in res.items()})
