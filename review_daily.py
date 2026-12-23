"""Build a dated review exclusively from public repository data."""
import json,statistics as st,math
from pathlib import Path
from html import escape
D=Path(__file__).resolve().parent
def load(name):
 p=D/name
 return json.loads(p.read_text(encoding="utf-8-sig")) if p.exists() else {}
def parts(data):
 groups={}
 for s in data['stocks']:
  if s.get('dp') is not None and s.get('cap'):groups.setdefault(s['ind'],[]).append(s)
 return {g:(sum(t['dp']*t['cap'] for t in a)/sum(t['cap'] for t in a),a) for g,a in groups.items()}
def review(data,soft,info=None):
 d=data['date'];p='soft_' if soft else ''
 raw=load(p+'confirmed_'+d+'.json')['data']
 m=load('confirmed_macros_'+d+'.json')['data']
 ratings=load(p+'confirmed_ratings_'+d+'.json').get('grades',[])
 amap=load('a_share_map'+('_soft' if soft else '')+'.json')
 groups=parts(data);t=data['totals']
 top=sorted(groups,key=lambda g:groups[g][0],reverse=True)
 intro=f"市值加权 {t['cap_w']:+.2f}%，等权 {t['arith']:+.2f}%，上涨 {t['up']}/{t['valid']}。最强为{top[0]}，最弱为{top[-1]}。"
 macro='　'.join(f"{k} {m[k]['dp']:+.2f}%" for k in ['^GSPC','^NDX','^SOX','RSP'] if k in m and m[k].get('dp') is not None)
 by={s['s']:s for s in data['stocks'] if s['s'] in raw and s.get('dp') is not None}
 syms,thesis,event,url=info or ('','量化初报。观察下一交易日等权表现能否持续跑赢标普，以及领涨行业的上涨家数能否过半。','收盘统计，个股催化尚待交叉核实。',p+'confirmed_'+d+'.json')
 picks=list(dict.fromkeys([k for k in syms.split() if k in by]+sorted(by,key=lambda k:abs(by[k]['dp'])*math.sqrt(by[k]['cap'] or 0),reverse=True)))[:6]
 cards=[]
 for k in picks:
  s=by[k];v=raw[k];g=s['ind'];a,peers=groups[g];rel=s['dp']-a
  sell=[dict(firm=escape(r['firm']),rating=escape(str(r.get('new') or '—')),tp='—',view='上次评级 '+escape(str(r.get('prev') or '—'))) for r in ratings if r.get('sym')==k and r.get('date')==d]
  cards.append(dict(sym=k,title=f"{g} · 相对行业 {rel:+.2f} 个百分点",dp=s['dp'],close=s['c'],cap=f"{s['cap']/100:.1f} 亿美元",vol=f"约 {v['volume']*s['c']/1e8:.1f} 亿美元" if v.get('volume') else '—',range52w=f"{v.get('year_low')} – {v.get('year_high')}",fund=f"{g}市值加权 {a:+.2f}%，{len(peers)} 家中 {sum(u['dp']>0 for u in peers)} 家上涨。{k} 对全池贡献约 {s['cap']*s['dp']/sum(u['cap'] or 0 for u in by.values()):+.2f} 个百分点。尚未据此调整盈利预测。",sellside=sell or [dict(firm='—',rating='未核实新增评级',tp='—',view='当日缓存未收录可用变动')],bull=[f"若突破当日高点 {v.get('high')} 且同业跟涨，修复更可信。"],bear=[f"若跌破当日低点 {v.get('low')} 且持续落后行业，关注下行风险。"],catalysts=[amap.get(g,{}).get('direction_note','跟踪下一次业绩指引与同业订单。')],technical=f"前收 {v.get('prev_close')}，收盘 {s['c']}，50 日均线 {v.get('avg50') or '—'}，200 日均线 {v.get('avg200') or '—'}。"))
 themes=[]
 for g in dict.fromkeys([by[k]['ind'] for k in picks]+sorted(top,key=lambda g:abs(groups[g][0]),reverse=True)):
  a,ss=groups[g]
  if abs(a)<.8:continue
  names='、'.join(amap.get(g,{}).get('a_shares',[])[:3])
  themes.append(dict(theme=g+' · '+('领涨观察' if a>0 else '下跌观察'),sectors=[g],sentiment='bull' if a>0 else 'bear',driver=f"市值加权 {a:+.2f}%，中位数 {st.median(s['dp'] for s in ss):+.2f}%。"+'，'.join(f"{s['s']} {s['dp']:+.2f}%" for s in sorted(ss,key=lambda s:-s['cap'])[:3]),cross_sector=(names+'。' if names else '')+amap.get(g,{}).get('direction_note','传导较弱，需用订单验证。'),duration='下两个交易日对照行业中位数与权重表现，分化扩大则降低延续判断。'))
  if len(themes)==4:break
 news=dict(tier1=dict(name='市场与事件',desc='事实及研究边界',items=[dict(src=f'<a href="{escape(url)}">查看原文</a>' if info else '行情缓存',title='当日背景',body=event,impact='结合板块广度复核。')]),tier2=dict(name='跨市场',desc='收盘涨跌',items=[dict(src='FMP',title='指数对照',body=macro,impact=intro)]))
 return dict(date=d,version=1,researched_at=d,market_structure=dict(narrative=macro+'。'+thesis),sector_beta=dict(tldr=intro+thesis,themes=themes),key_stocks=cards,news_tiers=news)
def extension(day):
 b=load('breadth_'+day+'.json')
 if not b or b.get('date')!=day:return ''
 n,u,av,mid=b['total']
 bars=''
 for g,(m,x,r,y) in sorted(b['groups'].items(),key=lambda pair:-pair[1][2]):
  color='#ff948a' if r>=0 else '#62d8b1'
  bars+=f'<div style="display:grid;grid-template-columns:minmax(125px,2fr) 1fr 68px 60px;gap:6px;align-items:center"><span>{escape(g)}</span><span style="background:#26384d"><i style="display:block;background:{color};width:{min(100,abs(r)*12)}%;height:6px"></i></span><span style="color:{color}">{r:+.2f}%</span><small>{x}/{m}</small></div>'
 return f'<details open style="margin:14px 0"><summary>扩展科技池 · FMP {n}/{b["universe"]} 具有当日行情　{u} 只上涨　等权 {av:+.2f}%　中位 {mid:+.2f}%</summary><small>含独立数字资产观察组。按行业等权涨跌排序，右列为上涨家数 / 有效样本。与原双池有重叠，勿合计。</small>{bars}</details>'

def history(pref,end):
 rows={}
 for f in sorted(D.glob(pref+'confirmed_20??-??-??.json')):
  day=f.stem[-10:]
  if day<=end:rows[day]=load(f.name)['data']
 if end>='2026-12-15' and '2026-12-14' not in rows and '2026-12-11' in rows:
  rows['2026-12-14']=recovered(rows['2026-12-11'],rows['2026-12-15'])
 return dict(sorted(rows.items()))
def recovered(a,b):
 return {k:dict(close=b[k]['prev_close'],dp=100*(b[k]['prev_close']/a[k]['close']-1)) for k in a.keys()&b.keys() if a[k].get('close') and b[k].get('prev_close')}
def dashboard(data,soft,manual):
 day=data['date'];pf='soft_' if soft else ''
 hist=history(pf,day);mac={k:load('confirmed_macros_'+k+'.json').get('data',{}) for k in list(hist)[-61:]}
 if '2026-12-14' in mac and not mac['2026-12-14']:
  mac['2026-12-14']=recovered(load('confirmed_macros_2026-12-11.json')['data'],load('confirmed_macros_2026-12-15.json')['data'])
 dates=list(mac);groups=parts(data)
 def daily(dt,ss):
  return [hist[dt][s['s']]['dp'] for s in ss if hist[dt].get(s['s'],{}).get('dp') is not None]
 def ret(ss,n):
  if len(dates)<n:return None
  r=[st.mean(v) if (v:=daily(dt,ss)) else None for dt in dates[-n:]]
  return None if None in r else 100*(math.prod(1+t/100 for t in r)-1)
 def fmt(x):return '—' if x is None else f'{x:+.2f}%'
 def cell(x):return f'<td style="color:{"#ff948a" if x and x>0 else "#62d8b1" if x else "#becada"}">{fmt(x)}</td>'
 def spark(ss):
  vals=[100];points=[]
  for dt in dates[-60:]:
   v=daily(dt,ss)
   if not v:continue
   vals.append(vals[-1]*(1+st.mean(v)/100));points.append((dt,vals[-1]))
  low=min(vals);span=max(vals)-low or 1
  xy=lambda i,y:f'{i*155/max(1,len(points)):.1f},{31-(y-low)*28/span:.1f}'
  line=' '.join(xy(i,y) for i,y in enumerate(vals))
  dots=''.join(f'<circle cx="{xy(i,y).split(",")[0]}" cy="{xy(i,y).split(",")[1]}" r="2.4" fill="transparent"><title>{dt} · {y:.2f}</title></circle>' for i,(dt,y) in enumerate(points,1))
  return f'<svg width="160" height="34" viewBox="-2 0 160 34"><polyline points="{line}" stroke="#88baff" stroke-width="1.6" fill="none"/>{dots}</svg>'
 m=mac[day]
 sp=m.get('^GSPC',{}).get('dp')
 vix=m.get('^VIX',{}).get('close')
 vr=[mac[d].get('SOXX',{}).get('dp') for d in dates[-20:]]
 rv=st.stdev(math.log1p(t/100) for t in vr)*math.sqrt(252) if len(vr)==20 and None not in vr else None
 risk=f'半导体 20 日年化波动 {rv:.1%} · 10% 控波模拟仓位 {min(1,.1/rv):.1%}' if rv else '半导体波动数据不足'
 prev=dates[-2];rank=sorted([(st.mean(a),g) for g,(_,ss) in groups.items() if (a:=daily(prev,ss))],reverse=True)
 leader=rank[0][1];today=ret(groups[leader][1],1)
 title='研究复盘' if manual else '量化初报 · 催化待核'
 rows=''
 for g,(_,ss) in sorted(groups.items(),key=lambda item:ret(item[1][1],1) or 0,reverse=True):
  one=ret(ss,1)
  rows+='<tr><td>'+escape(g)+'</td><td>'+str(sum(x>0 for x in daily(day,ss)))+'/'+str(len(ss))+'</td>'+cell(one)+cell(one-sp if sp is not None else None)+''.join(cell(ret(ss,n)) for n in [5,20,60])+'<td>'+spark(ss)+'</td></tr>'
 return f"""<section class="pulse"><style>.pulse{{background:#111e2d;border-radius:14px;padding:18px;margin:18px 0;color:#d9e6f6;font-size:14px;line-height:1.75}}.pulse summary{{cursor:pointer;color:#92c9ff}}.pulse table{{width:100%;white-space:nowrap;font-variant-numeric:tabular-nums}}.pulse td,.pulse th{{padding:5px;text-align:right;border-bottom:1px solid #2b4058}}.pulse td:first-child{{text-align:left}}.pulse small{{color:#aabfd2}}.pulse svg{{vertical-align:middle}}</style>
<b style="color:#91cbff">{title}　/　{day}</b><br>前日领涨复核　{leader} 从 {fmt(rank[0][0])} 到 {fmt(today)}。<br>风险环境　VIX {vix or '—'}　·　{risk}。模型仓位仅供观察，不代表实际交易。{extension(day)}
<details open><summary>行业强弱　·　点击收起　·　曲线悬停查看日期与净值</summary><div style="overflow:auto;max-height:390px"><table><thead style="position:sticky;top:0;background:#14283d"><tr><th>行业</th><th>上涨</th><th>当日</th><th>相对标普</th><th>5日</th><th>20日</th><th>60日</th><th>60日走势</th></tr></thead><tbody>{rows}</tbody></table></div>
<small>FMP 收盘缓存 · 当前分组按可得个股日涨跌等权复合，起点 100，按有记录的交易日计算。相对标普为日收益差，单位为百分点。12/14 由相邻收盘还原，缺失个股跳过。上方控波按 SOXX 日收益估算。下文主题使用市值加权。</small></details></section>"""

