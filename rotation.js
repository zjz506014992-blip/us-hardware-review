(()=>{
const R=data.rotation
document.querySelectorAll('.daily h2 em').forEach(x=>x.remove())
$('macro').innerHTML=Object.entries(data.macro).filter(([k])=>['^VIX','SOXX'].includes(k)).map(([k,[v,d]])=>'<span>'+k.replace('^','')+' '+fmt(v)+'　'+pct(d)+'</span>').join('')+(data.risk?'<small>SOXX 近20日年化波动 '+fmt(data.risk,1)+'%</small>':'')
if(!R){$('rotation').hidden=true;$('marketTitle').textContent='行业历史待补齐';if($('flows'))$('liqSlot').append($('flows'));return}
if($('flows'))$('liqSlot').append($('flows'))
const label=['当日','5日','20日','60日','今年以来','前5日'],num=x=>x==null?'—':(x>0?'+':'')+fmt(x),cell=(x,scale,tip='',unit='%')=>'<td title="'+esc(tip)+'" style="background:rgba('+(x>0?'225,82,67':'16,164,131')+','+(x?(.09+.46*Math.min(1,Math.abs(x)/(scale||1))):0)+')">'+(x==null?'—':num(x)+unit)+'</td>'
const idx=R.indices,ms=R.market.filter(a=>a[2]!=null).sort((a,b)=>b[3]-a[3]),count=ms.filter(a=>a[2]>0).length
$('marketTitle').textContent=ms.length?count+' / '+ms.length+' 个行业上涨，'+ms[0][1]+'近五日领先，'+ms.at(-1)[1]+'相对落后':'当日行业 ETF 待更新'
$('marketCards').innerHTML=idx.map(a=>'<div>'+a[1]+pct(a[2])+'<small>5日 '+num(a[3])+'%</small></div>').join('')
const cap=(rows,j)=>Math.max(...rows.map(a=>Math.abs(a[j]||0)),.01)
$('marketHeat').innerHTML='<table><thead><tr><th>行业 / ETF</th>'+label.slice(0,5).map(t=>'<th>'+t+'</th>').join('')+'</tr></thead><tbody>'+ms.map(a=>'<tr><td>'+a[1]+' <small>'+a[0]+'</small></td>'+a.slice(2).map((v,i)=>cell(v,cap(ms,i+2))).join('')+'</tr>').join('')+'</tbody></table>'
const F=data.flow
$('etfFlows').innerHTML=F?'<h3>ETF 申赎估算　<small>亿美元</small></h3><p class="micro">'+F.date+' 截止的一周 · 选取代表产品</p>'+F.rows.map(([k,v])=>'<div class="fundline">'+k+'<span><i style="background:'+(v>0?'#ff9388':'#55d8b1')+';width:'+Math.abs(v)*49/Math.max(...F.rows.map(r=>Math.abs(r[1])))+'%;margin-left:'+(50+Math.min(v,0)*49/Math.max(...F.rows.map(r=>Math.abs(r[1]))))+'%"></i></span><strong class="'+cl(v)+'">'+num(v)+'</strong></div>').join('')+'<p>'+esc(F.note)+'</p><small><a href="'+esc(F.url)+'" target="_blank" rel="noopener">ETFIQ ↗</a> 按份额变化估算，未覆盖全部产品，不代表行业总净流量。与价格截至日分开。</small>':'ETF 申赎暂无可核数据'
if(ms.length)$('marketDiff').innerHTML='<p>5 日最强　'+ms.slice(0,3).map(a=>a[1]+' '+pct(a[3])).join('　')+'</p><p>5 日最弱　'+ms.slice(-3).reverse().map(a=>a[1]+' '+pct(a[3])).join('　')+'</p><small>标普等权相对标普 500 近 5 日 '+num(idx[5][3]-idx[0][3])+' 个百分点。通信服务 XLC 包含互联网平台，区别于科技池中的通信硬件。</small>'
const all=R.rows[0],rowset=R.rows.slice(1),strip=s=>s.replace(/^\d+ |^独立 /,''),name=a=>a.h||strip(a.g)
let level=1,col=1,desc=true
const wave=a=>{let m=Math.max(...a.map(Math.abs),1),cmd='';a.forEach((v,i)=>{if(v!=null)cmd+=(i&&a[i-1]!=null?'L':'M')+(2+5*i)+' '+(14-v*12/m)});return '<svg viewBox="0 0 104 28"><path d="M0 14H104" stroke="#4b6075" stroke-dasharray="2 2"/><path d="'+cmd+'" fill="none" stroke="'+(a.at(-1)>0?'#fa9c87':'#5ddfc6')+'" stroke-width="1.8"/></svg>'}
opts($('rotParent'),groups,'全部一级行业')
function paint(){
 let method=$('rotMethod').selectedIndex,rel=$('rotMode').selectedIndex,q=$('rotSearch').value.trim().toLowerCase(),g=$('rotParent').value
 let a=rowset.filter(t=>(level===2?!!t.h:!t.h)&&(!g||g==t.g)&&(!q||(t.g+t.h).toLowerCase().includes(q)||S.some(r=>r[2]==t.g&&(!t.h||r[3]==t.h)&&r[0].toLowerCase().includes(q))))
 let val=(r,i)=>r.v[i][method]==null?null:r.v[i][method]-(rel?all.v[i][method]:0)
 a.sort((x,y)=>val(x,col)==null?1:val(y,col)==null?-1:(desc?-1:1)*(val(x,col)-val(y,col)))
 $('level1').classList.toggle('active',level===1);$('level2').classList.toggle('active',level===2)
 $('rotationCount').textContent=a.length+' 组 · '+label[col]+(desc?'降序':'升序')+' · 点表头排序'
 let candidates=a.filter(x=>x.v[1][2]>=4&&x.v[1][2]>=.7*x.n),strong=candidates.filter(x=>x.v[1][0]>all.v[1][0]&&x.v[1][1]>all.v[1][1]&&x.v[1][3]/x.v[1][2]>=.6).sort((a,b)=>b.v[1][1]-a.v[1][1]),weak=candidates.filter(x=>x.v[1][0]<all.v[1][0]&&x.v[1][1]<all.v[1][1]&&x.v[1][3]/x.v[1][2]<=.4).sort((a,b)=>a.v[1][1]-b.v[1][1])
 const side=(a,t)=>'<div><strong>'+t+'</strong>'+ (a.slice(0,3).map(x=>'<p>'+esc(name(x))+'　'+pct(x.v[1][1])+'　<small>'+x.v[1][3]+'/'+x.v[1][2]+' 涨</small></p>').join('')||'<p>没有符合条件的板块</p>')+'</div>'
 $('signalSummary').innerHTML='<div class="sides">'+side(strong,'近 5 日相对走强 · 中位涨跌')+side(weak,'近 5 日相对走弱 · 中位涨跌')+'</div><p class="micro">均值和中位数同时跑赢或跑输全池，上涨占比 ≥60% 或 ≤40%，至少 4 只有效且覆盖 ≥70%。仅衡量偏好变化。</p>'
 const order=[0,5,1,2,3,4],scale=order.map(i=>Math.max(.1,...a.map(r=>Math.abs(val(r,i)||0)).sort((a,b)=>a-b).slice(0,Math.ceil(.9*a.length))))
 const make=r=>'<tr class="'+(r===all?'pin':'jump')+'"><td><button data-inspect="'+R.rows.indexOf(r)+'">'+esc(name(r))+' <small>'+r.n+(r.n<4?' ⚠':'')+'</small></button></td>'+order.map((i,j)=>cell(val(r,i),scale[j],label[i]+' · 有效 '+r.v[i][2]+' / '+r.n+' · 上涨 '+r.v[i][3]+' · 等权 '+num(r.v[i][0])+'% · 中位 '+num(r.v[i][1])+'%',rel?'':'%')).join('')+'<td>'+r.v[1][3]+'/'+r.v[1][2]+'</td><td>'+wave(r.w)+'</td><td><button data-open="'+R.rows.indexOf(r)+'">个股 ↘</button></td></tr>'
 if(level===1&&!q&&!g){
  const prev=all.v[5][0],now=all.v[1][0],rank=a.filter(r=>r.v[1][2]>=5&&r.v[5][2]>=5).map(r=>[name(r),r.v[1][0]-now-r.v[5][0]+prev,r.v[1][0],r.v[5][0]]).sort((x,y)=>y[1]-x[1])
  if(rank.length>1)$('signalSummary').innerHTML+='<div class="signal">'+[rank[0],rank.at(-1)].map(([k,d,v,u])=>esc(k)+' '+pct(u)+' → '+pct(v)+' <small>相对全池变化 '+num(d)+' 个百分点</small>').join('<br>')+'</div><small>前 5 日 → 近 5 日，按相对全池的等权涨幅变化选取两端。走强也可能只是跌幅收窄。</small>'
 }
 $('rotaTable').innerHTML='<table><thead><tr><th>板块 / 样本数</th>'+order.map(i=>'<th data-period="'+i+'" style="cursor:pointer">'+label[i]+(i===col?(desc?' ↓':' ↑'):'')+'</th>').join('')+'<th>5日上涨</th><th>滚动5日等权</th><th>下钻</th></tr></thead><tbody>'+make(all)+a.map(make).join('')+'</tbody></table>'
 $('rotaTable').scrollTop=0
 $('coverage').textContent='有效样本　'+[1,2,3,4].map(i=>label[i]+' '+all.v[i][2]).join('　')+'。年初基准 '+R.base+'，完整复权数据截至 '+(R.asof>data.day?data.day:R.asof)+'。'+(R.asof<data.day?'最新段以每日行情衔接，待复核分红拆股。':'')+(rel?'单位为百分点。':'')+' ⚠ 少于 4 只。各列色深按绝对值第 90 分位封顶。'
}
function choose(i){level=i;if(i===1)$('rotParent').value='';paint()}
$('level1').onclick=()=>choose(1);$('level2').onclick=()=>choose(2);$('rotParent').onchange=()=>choose(2)
$('rotSearch').oninput=$('rotMethod').onchange=$('rotMode').onchange=paint
$('clearRot').onclick=()=>{$('rotSearch').value='';$('rotMethod').selectedIndex=$('rotMode').selectedIndex=0;col=1;desc=true;choose(1)}
$('rotaTable').onclick=e=>{let b=e.target.closest('button,th');if(!b)return;let t=b.dataset
 if(t.period!=null){let i=+t.period;desc=col===i?!desc:true;col=i;paint();return}
 let r=R.rows[t.inspect??t.open];if(!r)return
 if(t.inspect!=null&&!r.h&&r!==all){$('rotParent').value=r.g;$('rotSearch').value='';choose(2);return}
 $('reset').click();$('group').value=r===all?'':r.g;subs();$('sub').value=r.h;draw();$('stocks').scrollIntoView()
}
paint()
})()
