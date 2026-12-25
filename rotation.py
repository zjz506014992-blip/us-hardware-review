"""Fixed current universe. Endpoints only, no pre-IPO backfill."""
import json,statistics as st
from pathlib import Path
D=Path(__file__).parent
SECT=dict(XLK='信息技术',XLC='通信服务',XLY='非必需消费',XLP='必需消费',XLF='金融',XLV='医疗保健',XLI='工业',XLE='能源',XLB='材料',XLU='公用事业',XLRE='房地产')
INDEX={'^GSPC':'标普500','^NDX':'纳指100','^DJI':'道指','^RUT':'罗素2000','^SOX':'费城半导体','RSP':'标普等权'}
def read(f):
 return json.loads((D/f).read_text(encoding='utf-8-sig'))
def build(day,pool,stocks):
 path='history_adj_'+day[:4]+'.json'
 if not (D/path).exists():
  path='history_adj_'+str(int(day[:4])-1)+'.json'
  if not (D/path).exists():return None
 raw=read(path);hist=raw['values'];ds=[d for d in raw['dates'] if d<=day]
 for k in hist:hist[k]=hist[k][:len(ds)]
 for f in sorted(D.glob('market_????-??-??.json')):
  d=f.stem[7:]
  if ds[-1]<d<=day:
   m=read(f);ds.append(d)
   for k,y in hist.items():
    v=m.get(k);y.append(y[-1]*v[1]/v[2] if v and v[1] and v[2] and y[-1] else (v[1] if v else None))
 if ds[-1]!=day:return None
 prev=max(i for i,d in enumerate(ds) if d[:4]<day[:4])
 def change(y,i,j=-1):
  return 100*(y[j]/y[i]-1) if y and y[i] and y[j] else None
 def rets(y):return [change(y,i) for i in (-2,-6,-21,-61,prev)]+[change(y,-11,-6)]
 def clean(v):return round(v,4) if v!=None else None
 def avg(x):return clean(st.mean(x)) if x else None
 sets={'全池':[]};subs={};metrics={};lookup={x[0]:x for x in stocks}
 for k,_,g,h in pool:
  y=hist.get(k,[None]*len(ds));a=rets(y);r=lookup[k];a[0]=r[4]
  if not r[5]:a[:5]=[None]*5
  r[12:15]=[clean(i) for i in a[1:4]]
  if r[5] and y[-1]:
   scale=r[5]/y[-1]
   y=[round(i*scale,6) if i else None for i in y]
  r[15]=y;r.extend([None,clean(a[4])])
  metrics[k]=a;sets['全池'].append(k);sets.setdefault(g,[]).append(k);subs.setdefault((g,h),[]).append(k)
 def row(g,h,ks):
  vs=[[metrics[k][i] for k in ks if metrics[k][i]!=None] for i in range(6)]
  vals=[[avg(a),clean(st.median(a)) if a else None,len(a),sum(x>0 for x in a)] for a in vs]
  wave=[avg([v for k in ks if (v:=change(hist.get(k),j-5,j))!=None]) for j in range(-21,0)]
  return dict(g=g,h=h,n=len(ks),v=vals,w=wave)
 rows=[row(g,'',ks) for g,ks in sets.items()]+[row(g,h,ks) for (g,h),ks in subs.items()]
 def funds(a):
  return [[k,label,*[clean(x) for x in rets(hist.get(k))[:5]]] for k,label in a.items()]
 return dict(dates=ds,base=ds[prev],asof=raw['asof'],rows=rows,market=funds(SECT),indices=funds(INDEX))
if __name__=='__main__':
 import sys
 pool=read('universe.json');day=sys.argv[1];m=read('market_'+day+'.json')
 obj=build(day,pool,[[*r,*m.get(r[0],[None]*8),None,None,None,[]] for r in pool])
 for x in sorted(obj['rows'][:14],key=lambda x:-x['v'][1][0]):
  print(x['g'],[round(v[0],2) if v[0]!=None else None for v in x['v']],x['v'][1][1:],x['v'][4][2])
 print(obj['market'])
