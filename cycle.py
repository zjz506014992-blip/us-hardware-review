"""Dated market research with as-of charts and explicit phase boundaries."""
import json
from pathlib import Path
from html import escape as esc
from rotation import SECT, INDEX, read
from daily_brief import cards, pct

def render(day,pool):
    path=Path(__file__).parent
    name='cycle_'+day+'.json'
    exists=(path/name).exists()
    note=read(name) if exists else {}
    if exists: assert note['date']==day
    history='history_adj_'+day[:4]+'.json'
    if not (path/history).exists():return ''
    data=read(history)
    dates=[d for d in data['dates'] if d<=day]
    if not dates or dates[-1]!=day or len(dates)<11:
        return '<div class="box">本期市场阶段数据待更新，未沿用前期结论。</div>'
    h=data['values']
    end=len(dates)-1
    first,mid=[dates.index(v) for v in note['anchors']] if exists else (end-10,end-5)
    assert 0<=first<mid<end
    def get(k,i):
        return h[k][i] if k in h and i<len(h[k]) else None
    def ret(k,i,j):
        a,b=get(k,i),get(k,j)
        return (b/a-1)*100 if a and b else None
    def breadth(i):
        out=[]
        for n in (20,60):
            z=[h[k][i-n+1:i+1] for k,*_ in pool if k in h and i>=n-1]
            z=[v for v in z if len(v)==n and all(v)]
            out.extend([round(100*sum(v[-1]*n>sum(v) for v in z)/len(z),1) if z else None,len(z)])
            if n==20:out.extend([sum(v[-1]==max(v) for v in z),sum(v[-1]==min(v) for v in z)])
        return out
    names={**INDEX,'IGV':'软件 ETF',**SECT}
    def row(k):
        return '<tr><td>'+names[k]+'</td>'+''.join('<td>'+pct(ret(k,a,b))+'</td>' for a,b in [(first,mid),(mid,end),(first,end),(end-1,end)])+'</tr>'
    def table(keys):
        return '<div class="cscroll"><table><thead><tr><th>资产</th><th>'+dates[first][5:]+' → '+dates[mid][5:]+'</th><th>'+dates[mid][5:]+' → '+day[5:]+'</th><th>全段</th><th>当日</th></tr></thead><tbody>'+''.join(map(row,keys))+'</tbody></table></div>'
    records=[[dates[i],*[get(k,i) for k in ('^GSPC','RSP','^RUT','^SOX','^VIX','^TNX')],*breadth(i)] for i in range(max(0,end-60),end+1)]
    def bars(label,arr):
        return '<div><h3>'+label+'</h3>'+''.join(f'<div class="cbar"><span>{esc(lbl)}</span><i><b style="width:{v[0]}%"></b></i><strong>{v[0]}%</strong><small>{v[1]}</small></div>' for lbl,*v in arr)+'</div>'
    wide=note.get('width')
    width='<p>本日全美股宽度未获核实。下图仅为自选池。</p>'
    if wide:
        assert len(wide['ma'])==4 and all(0<=x<=100 for x in wide['ma'])
        width='<div class="cpair">'+bars('美国普通股 · 均线上方占比',[[str(n)+' 日',v,''] for n,v in zip([10,50,100,200],wide['ma'])])+bars('50 日线上方 · 近十个交易日',[[k,v,f'{v-a:+.1f}pp'] for k,a,v in wide['trend']])+'</div><small>截至 '+day+' · 右栏显示期末占比及窗口内变化（百分点）。小盘为近似样本。<a href="https://www.thetrading.tools/stocks-above-moving-average">TheTrading.Tools ↗</a></small>'
    def notes(k):return cards(note[k]) if note.get(k) else ''
    chart=json.dumps(records,allow_nan=False)
    sectors=sorted(SECT,key=lambda k:ret(k,mid,end) if ret(k,mid,end)!=None else -999,reverse=True)
    tpl=(path/'cycle.template').read_text(encoding='utf-8-sig')
    for k,v in dict(title=esc(note.get('title','近十日 · 前后两个五日窗口')),lead=esc(note.get('lead','量化初报，阶段研判待核实。')),chart=chart,anchors=json.dumps([dates[first],dates[mid]]),phase=table(list(names)[:7]),sectors=table(sectors),width=width,why=notes('why'),checks=notes('checks'),analysis=esc(note.get('analysis','')),diagnosis=esc(note.get('diagnosis',''))).items():
        tpl=tpl.replace('%%'+k+'%%',v)
    return tpl
