"""Unified daily edition. Never substitute an earlier quote for a missing close."""
import json, statistics, math, re
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def read(name,default=None):
 f=ROOT/name
 return json.loads(f.read_text(encoding='utf-8-sig')) if f.exists() else default
def save(name,obj):
 (ROOT/name).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')),encoding='utf8')
def snapshot(day,qs):
 pool=read('universe.json')
 vals={}
 for sym,*_ in pool:
  q=qs.get(sym,{})
  if not q.get('timestamp') or datetime.fromtimestamp(q['timestamp'],ZoneInfo('America/New_York')).date().isoformat()!=day:continue
  if q.get('price') and q.get('changePercentage') is not None:
   vals[sym]=[q.get(f) for f in ('changePercentage','price','previousClose','volume','marketCap','dayHigh','dayLow','open')]
 current=read('market_'+day+'.json',{})
 current.update(vals)
 # Nasdaq ECA2026-981. Some feeds still carry the pre-consolidation close.
 if day=='2026-12-28' and 'SMX' in current and current['SMX'][2]==2.44:
  z=current['SMX'];z[2]=2.44*3.737366;z[0]=round(100*(z[1]/z[2]-1),6)
 if len(current)<.9*len(pool):raise ValueError('Full universe data coverage below 90%')
 save('market_'+day+'.json',current)
def breadth(day):
 q=read('market_'+day+'.json',{})
 if not q:return
 groups={}
 pool=read('universe.json')
 for k,_,g,_ in pool:
  if k in q and q[k][0] is not None:groups.setdefault(g,[]).append(q[k][0])
 def stat(a):return [len(a),sum(x>0 for x in a),round(statistics.mean(a),2),round(statistics.median(a),2)]
 save('breadth_'+day+'.json',dict(date=day,universe=len(pool),total=stat(sum(groups.values(),[])),groups={g:stat(a) for g,a in sorted(groups.items())}))
def make(day):
 pool=read('universe.json')
 assert len(pool)==len(set(r[0] for r in pool))
 dates=sorted({p.stem[-10:] for p in ROOT.glob('confirmed_20??-??-??.json') if p.stem[-10:]<=day})[-61:]
 assert dates[-1]==day
 hist={}
 for dt in dates:
  prices={}
  for pref in ('','soft_'):
   for sym,v in read(pref+'confirmed_'+dt+'.json',{}).get('data',{}).items():
    prices[sym]=[v.get('dp'),v.get('close'),v.get('prev_close'),v.get('volume'),(v.get('cap') or 0)*1e6,v.get('high'),v.get('low'),None]
  current=read('market_'+dt+'.json',{})
  if current:prices=current
  hist[dt]=prices
 if '2026-12-15' in dates and '2026-12-11' in dates and '2026-12-14' not in dates:
  hist['2026-12-14']={k:[None,v[2]] for k,v in hist['2026-12-15'].items() if v[2]}
 dates=sorted(hist)[-61:]
 stocks=[]
 for row in pool:
  sym=row[0]
  v=hist[day].get(sym,[None]*8)
  past=[hist[d].get(sym,[None,None])[1] for d in dates]
  returns=[round(100*(v[1]/past[-1-n]-1),2) if len(past)>n and past[-1-n] and v[1] else None for n in (5,20,60)]
  stocks.append([*row,*v,*returns,past])
 books=[]
 for pref in ('','soft_'):
  n=read(pref+'narrative_'+day+'.json',{})
  books.append(n)
 m=read('confirmed_macros_'+day+'.json',{}).get('data',{})
 macro={k:[m[k].get('close'),m[k].get('dp')] for k in ('^GSPC','^NDX','^SOX','^VIX','RSP','SOXX') if k in m}
 rv=[read('confirmed_macros_'+dt+'.json',{}).get('data',{}).get('SOXX',{}).get('dp') for dt in dates[-20:]]
 risk=None
 if len(rv)==20 and None not in rv:
  risk=statistics.stdev(math.log1p(v/100) for v in rv)*math.sqrt(252)*100
 archive=sorted(set([day]+[p.stem[4:] for p in ROOT.glob('all-20??-??-??.html')]),reverse=True)
 from rotation import build
 rot=build(day,pool,stocks)
 if rot:
  dates=rot.pop('dates')
  for a in rot['indices']+rot['market']:
   if a[0] in m and m[a[0]].get('dp')!=None:a[2]=m[a[0]]['dp']
 flow=max((t for t in read('etf_flow.json',[]) if t['date']<=day),key=lambda t:t['date'],default=None)
 payload=dict(rotation=rot,flow=flow,stocks=stocks,day=day,books=books,macro=macro,dates=dates,risk=risk,archive=archive)
 from daily_brief import daily
 from cycle import render
 page=(ROOT/'unified.template').read_text(encoding='utf-8-sig').replace('<!--ROT-->',''.join((ROOT/'rotation.template').read_text(encoding='utf-8-sig'))).replace('/*ROTJS*/',(ROOT/'rotation.js').read_text(encoding='utf-8-sig')).replace('/*PAYLOAD*/',json.dumps(payload,ensure_ascii=False,allow_nan=False,separators=(',',':')).replace('<',r'\u003c')).replace('<!--CYCLE-->',render(day,pool)).replace('__DAY__',day).replace('<!--DAILY-->',daily(day))
 (ROOT/('all-'+day+'.html')).write_text(page,encoding='utf8')
 if day==archive[0]:(ROOT/'index.html').write_text(page,encoding='utf8')
 print('Unified',day,len(stocks),sum(r[4]!=None for r in stocks))
if __name__=='__main__':
 import sys
 make(sys.argv[1])

