"""Daily notes are tied to one NY trading date. No prior narrative fallback."""
from html import escape as e
from pathlib import Path
import json,statistics as st
D=Path(__file__).parent
def load(f):
 return json.loads((D/f).read_text(encoding='utf-8-sig'))
def pct(x):
 if x is None:return '—'
 return f'<b class="{("up" if x>0 else "dn" if x<0 else "")}">{x:+.2f}%</b>'
def stats(a):
 if not a:return (None,None,None,'—')
 x=[r[0] for r in a]
 b=[(r[0],r[4]/(1+r[0]/100)) for r in a if r[4] and r[0]>-100]
 return st.mean(x),st.median(x),sum(v*w for v,w in b)/sum(w for v,w in b) if b else None,f'{sum(v>0 for v in x)}/{len(x)}'
def cards(a):
 s=''
 for title,desc,*links in a:
  s+='<article><h3>'+e(title)+'</h3><p>'+e(desc)+'</p>'+''.join(f'<a target="_blank" rel="noopener" href="{e(url)}">{e(label)} ↗</a>　' for label,url in links if url.startswith('https://'))+'</article>'
 return '<div class="panels">'+s+'</div>'
def daily(day):
 f='brief_'+day+'.json'
 if not (D/f).exists():return '<div class="box" id="flows">流动性与当日事件待核验，请以已核实的研究版为准。</div>'
 n=load(f);assert n['date']==day
 p=load('universe.json')
 days=sorted(k.stem[7:] for k in D.glob('market_????-??-??.json') if k.stem[7:]<=day)[-6:]
 assert days[-1]==day
 hist=[load('market_'+d+'.json') for d in days]
 def calc(g,m):
  return stats([m[k] for k,_,i,_ in p if (not g or g==i) and k in m and m[k][0]!=None])
 def tr(g):
  a=[calc(g,m) for m in hist]
  av,med,w,u=a[-1]
  trend=''.join('<span style="border-bottom:3px solid transparent;background:linear-gradient(to right,'+('#ef9186' if (t[0] or 0)>0 else '#43bba5')+' '+str(min(100,abs(t[0] or 0)*20))+'%,#26394a 0) bottom / 100% 3px no-repeat;padding-bottom:4px" title="'+d+' · 上涨 '+t[3]+'">'+pct(t[0])+'</span>' for t,d in zip(a,days))
  return '<div class="sectorRow"><button data-jump="'+e(g or '全池')+'">'+e(g or '全池')+'</button><div class="strip">'+trend+'</div><span>'+pct(med)+'</span><span>'+pct(w)+'</span><span>'+(a[-2][3] if len(a)>1 else '—')+' → '+u+'</span><small>'+e(n['sectors'].get(g or '全池','点击行业查看个股'))+'</small></div>'
 groups=sorted(set(i[2] for i in p),key=lambda g:-(calc(g,hist[-1])[0] or 0))
 assert set(groups)==set(n['sectors'])-{'全池'}
 rows=tr('')+''.join(tr(g) for g in groups)
 return f"""<style>
 .briefnav{{display:flex;flex-wrap:wrap;gap:10px 20px;padding:5px}}.panels{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}}.panels article{{padding:15px;background:#0b1927;border-radius:9px;border-top:2px solid #36536a;overflow-wrap:anywhere}}.panels p{{color:#cad9e6}}.panels h3{{color:#9adfd6;font-size:16px}}.daily h2{{margin-top:0}}.daily h2 em{{color:#65d4c1;font:14px monospace;margin-right:12px}}.comparisons{{overflow:auto}}.sectorRow{{min-width:980px;display:grid;align-items:center;grid-template-columns:175px {len(days)*68}px 70px 70px 140px minmax(260px,1fr);gap:8px;border-bottom:1px solid #24394c;padding:8px 0;text-align:center;font-size:13px}}.sectorRow button{{text-align:left;padding:6px;background:#152d42}}.strip{{display:grid;grid-template-columns:repeat({len(days)},1fr);gap:2px}}.strip b{{display:block;padding:5px 0;border-radius:4px}}.strip b.up{{background:#402733}}.strip b.dn{{background:#103c39}}.sectorRow small{{text-align:left;color:#bed0e1;font-size:13px}}.daily .tag{{color:#92c3ed;letter-spacing:2px;font-size:12px}}.daily .focus{{margin-bottom:16px;font-size:16px}}@media(max-width:760px){{.panels{{grid-template-columns:1fr}}.sectorRow button{{position:sticky;left:0}}.sectorRow{{grid-template-columns:125px {len(days)*68}px 70px 70px 140px 290px}}.sectorRow button{{font-size:12px}}.daily.box{{padding:14px}}}}
 </style><div class="briefnav"><a href="#sectors" onclick="document.getElementById('sectors').open=true">行业对比</a><a href="#drivers">涨跌归因</a><a href="#results">当日财报</a><a href="#next">下日验证</a></div>
 <details class="box daily" id="sectors"><summary>逐行业归因与每日广度 · 展开</summary><div class="tag">MARKET BREADTH　/　{day}</div><h2>{e(n['headline'])}</h2><p class="focus">{e(n['summary'])}</p>
 <div class="comparisons"><div class="sectorRow"><strong>行业 ↓ 当日等权排序</strong><div class="strip">{''.join('<span>'+d[5:]+'</span>' for d in days)}</div><span>中位数</span><span>市值加权</span><span>上涨家数　前 → 今</span><span>谁在推动 · 哪些没跟上</span></div>{rows}</div>
 <small>日期列为每日等权涨跌，线长按绝对值 5% 封顶，悬停查看广度。其余为当日数据，市值按收盘市值和日收益倒推前收权重。缺报价不计入，权重缺失只剔除加权项。横向滑动查看全部列，点行业查看成分股。来源 FMP。</small></details>
 """+''.join('<section class="box daily" id="'+k+'"><h2><em>0'+str(i)+'</em>'+label+'</h2>'+cards(n[k])+'</section>' for i,(k,label) in enumerate([('drivers','涨跌归因与反证'),('results','业绩披露与预期差'),('flows','流动性与机械调仓'),('next','下一交易日与 A 股映射')],2))+"""<script>document.querySelectorAll('[data-jump]').forEach(b=>b.onclick=()=>Array.from(document.querySelectorAll('#bars button')).find(v=>v.dataset.group===b.dataset.jump)?.click())</script>"""

