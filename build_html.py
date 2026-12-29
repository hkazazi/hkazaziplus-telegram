import json,collections,datetime
msgs=json.load(open('/home/hatch/workspace/hkazaziplus-archive/data/messages.json'))
cats=collections.Counter(m['category'] for m in msgs)
tags=collections.Counter(t for m in msgs for t in m['tags'])
data=json.dumps(msgs,ensure_ascii=False).replace('</','<\\/')
updated=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3,minutes=30))).strftime('%Y-%m-%d %H:%M')
html=f'''<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>آرشیو کانال HK plus</title>
<link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;700;900&display=swap" rel="stylesheet">
<style>
*{{box-sizing:border-box;font-family:Vazirmatn,Tahoma,sans-serif}}body{{margin:0;background:#0f1115;color:#f2f3f5;line-height:1.9}}
.wrap{{max-width:1100px;margin:auto;padding:20px}}h1{{font-size:28px;margin:8px 0}}.sub{{color:#aeb6c2}}
.controls{{position:sticky;top:0;background:#0f1115ee;padding:12px 0;z-index:5;display:grid;gap:10px}}
input,select{{width:100%;padding:12px;border-radius:12px;border:1px solid #333;background:#171b22;color:#fff;font-size:16px}}
.row{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px}}@media(max-width:700px){{.row{{grid-template-columns:1fr}}}}
.chips{{display:flex;flex-wrap:wrap;gap:8px}}.chip{{border:1px solid #3a4250;background:#171b22;color:#fff;border-radius:999px;padding:4px 12px;cursor:pointer}}
.chip.on{{background:#f5c518;color:#111;border-color:#f5c518;font-weight:700}}
.card{{background:#171b22;border:1px solid #2a303b;border-radius:16px;padding:16px;margin:14px 0}}
.meta{{display:flex;flex-wrap:wrap;gap:8px;color:#aeb6c2;font-size:13px}}.badge{{background:#232936;border-radius:999px;padding:2px 10px}}
.real{{font-weight:900}}.hi{{color:#4ade80}}.mid{{color:#f5c518}}.lo{{color:#f87171}}
.text{{white-space:pre-wrap;word-break:break-word;margin:10px 0}}a{{color:#7cc4ff}}.tag{{cursor:pointer;color:#f5c518}}
.gh{{background:#101820;border-right:4px solid #4ade80;padding:10px 14px;border-radius:10px;margin:10px 0}}
footer{{color:#8b93a1;text-align:center;padding:30px}}
</style></head><body><div class="wrap">
<h1>آرشیو کانال HK plus حسین بینوشا</h1>
<div class="sub">{len(msgs)} پیام از @hkazaziplus · آخرین به‌روزرسانی: {updated} تهران · درصد واقعیت برآوردی و بر اساس متن/لینک است، نه حکم قطعی.</div>
<div class="controls">
<input id="q" placeholder="سرچ در متن، عنوان، تگ، لینک...">
<div class="row"><select id="cat"><option value="">همه کتگوری‌ها</option>{''.join(f'<option>{c} ({n})</option>' for c,n in cats.most_common())}</select>
<select id="real"><option value="">همه درصدها</option><option value="80">واقعیت ۸۰٪ به بالا</option><option value="50">۵۰ تا ۷۹٪</option><option value="0">زیر ۵۰٪</option></select>
<select id="kind"><option value="">همه نوع‌ها</option><option value="x">فقط دارای لینک X</option><option value="gh">فقط دارای گیت‌هاب</option><option value="offer">فقط آفر و رایگان</option></select></div>
<div class="chips" id="tags">{''.join(f'<button class="chip" data-tag="{t}">{t} ({n})</button>' for t,n in tags.most_common(24))}</div>
<div class="sub" id="count"></div></div>
<div id="list"></div><footer>فونت وزیرمتن، به یاد صابر راستی‌کردار</footer></div>
<script>
const DATA={data};let activeTag='';
const $=id=>document.getElementById(id);
function esc(s){{return (s||'').replace(/[&<>"']/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]))}}
function render(){{
 const q=$('q').value.trim().toLowerCase(),cat=$('cat').value.replace(/ \\(\\d+\\)$/,''),real=$('real').value,kind=$('kind').value;
 const rows=DATA.filter(m=>{{
  const blob=(m.title+' '+m.text+' '+m.category+' '+m.tags.join(' ')+' '+m.links.join(' ')+' '+(m.x_posts||[]).map(p=>(p.author||'')+' '+p.summary).join(' ')).toLowerCase();
  if(q&&!blob.includes(q))return false; if(cat&&m.category!==cat)return false;
  if(activeTag&&!m.tags.includes(activeTag))return false;
  if(real==='80'&&m.reality<80)return false; if(real==='50'&&(m.reality<50||m.reality>=80))return false; if(real==='0'&&m.reality>=50)return false;
  if(kind==='x'&&!m.x_links.length)return false; if(kind==='gh'&&!m.github.length)return false; if(kind==='offer'&&m.category!=='آفر و رایگان')return false;
  return true}}).slice().reverse();
 $('count').textContent=rows.length+' پیام پیدا شد';
 $('list').innerHTML=rows.map(m=>`<article class="card">
  <div class="meta"><span class="badge">#${{m.id}}</span><span class="badge">${{esc(m.category)}}</span><span>${{m.date.slice(0,10)}}</span>
  <span class="real ${{m.reality>=80?'hi':m.reality>=50?'mid':'lo'}}">واقعیت: ${{m.reality}}٪</span><a href="${{m.url}}" target="_blank">پیام تلگرام</a></div>
  <h3>${{esc(m.title)}}</h3><div class="text">${{esc(m.text||'[پیام مدیایی بدون متن]')}}</div>
  <div class="sub">مبنای درصد: ${{esc(m.reality_reason)}}</div>
  ${{m.github.map(g=>`<div class="gh"><b>گیت‌هاب:</b> <a href="${{g.url}}" target="_blank">${{esc(g.repo)}}</a> ${{g.stars?'· ⭐ '+g.stars.toLocaleString('fa-IR'):''}} · ${{esc(g.status)}}<br>${{esc(g.summary)}}</div>`).join('')}}
  ${{(m.x_posts||[]).map(p=>`<div class="gh" style="border-color:#7cc4ff"><b>پست X</b> ${{p.author?'@'+esc(p.author):''}} · ${{esc(p.status)}}<br>${{esc(p.summary)}}<br><a href="${{p.url}}" target="_blank">${{esc(p.url)}}</a></div>`).join('')}}
  <div>${{m.tags.map(t=>`<span class="tag" onclick="setTag('${{t}}')">#${{esc(t)}}</span>`).join(' ')}}</div></article>`).join('');
}}
function setTag(t){{activeTag=activeTag===t?'':t;document.querySelectorAll('.chip').forEach(c=>c.classList.toggle('on',c.dataset.tag===activeTag));render()}}
document.querySelectorAll('.chip').forEach(c=>c.onclick=()=>setTag(c.dataset.tag));
['q','cat','real','kind'].forEach(id=>$(id).addEventListener('input',render));render();
</script></body></html>'''
open('/home/hatch/workspace/hkazaziplus-archive/index.html','w').write(html)
print(len(html))
