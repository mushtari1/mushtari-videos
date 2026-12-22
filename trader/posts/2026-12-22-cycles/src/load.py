import json,csv,datetime,openpyxl
def yh(sym,field='close'):
    d=json.load(open(sym+'.json'))['chart']['result'][0]; q=d['indicators']['quote'][0]
    out={}
    for t,v in zip(d['timestamp'],q[field]):
        if v is None: continue
        dt=datetime.datetime.fromtimestamp(t,datetime.UTC); out[(dt.year,dt.month)]=v
    return out
def series():
    S={}
    g={}
    for r in csv.DictReader(open('gold.csv')):
        y,m=map(int,r['Date'][:7].split('-')); g[(y,m)]=float(r['Price'])
    for k,v in yh('GC%3DF').items():
        if k not in g: g[k]=v
    S['gold']=g
    wb=openpyxl.load_workbook('pink.xlsx',read_only=True); rows=list(wb['Monthly Prices'].iter_rows(values_only=True))
    s={}
    for r in rows[6:]:
        if r[0] and r[71] not in (None,'…','..'):
            y,m=int(r[0][:4]),int(r[0][5:]); s[(y,m)]=float(r[71])
    for k,v in yh('SI%3DF').items():
        if k not in s: s[k]=v
    dd=json.load(open('sid.json'))['chart']['result'][0]; sd={}
    for a,b in zip(dd['timestamp'],dd['indicators']['quote'][0]['close']):
        if b: dt=datetime.datetime.fromtimestamp(a,datetime.UTC); sd[(dt.year,dt.month)]=b
    for k,v in sd.items():
        if k not in s: s[k]=v
    S['silver']=s
    dd=json.load(open('dxyd.json'))['chart']['result'][0]; dx={}
    for a,b in zip(dd['timestamp'],dd['indicators']['quote'][0]['close']):
        if b: dt=datetime.datetime.fromtimestamp(a,datetime.UTC); dx[(dt.year,dt.month)]=b
    S['dxy']=dx
    S['btc']={k:v for k,v in yh('BTC-USD').items() if k>=(2016,1)}
    o={}
    for r in csv.DictReader(open('wti-monthly.csv')):
        y,m=map(int,r['Date'][:7].split('-')); o[(y,m)]=float(r['Price'])
    for k,v in yh('CL%3DF').items():
        if k not in o: o[k]=v
    S['oil']=o
    return {n:{k:v for k,v in sorted(d.items()) if k>=(1986,1) and k<=(2026,12)} for n,d in S.items()}
