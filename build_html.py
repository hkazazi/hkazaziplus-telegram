import json, collections, datetime, re

BASE = '/home/hatch/workspace/hkazaziplus-archive'
msgs = json.load(open(f'{BASE}/data/messages.json'))
cats = collections.Counter(m['category'] for m in msgs)
tags = collections.Counter(t for m in msgs for t in m['tags'])

def redact(obj):
    if isinstance(obj, str):
        obj = re.sub(r'sk-[A-Za-z0-9_-]{8,}', '[REDACTED]', obj)
        obj = re.sub(r'([?&](?:token|mcp_token|api_key|access_token|key)=)[^&\s"\']+', r'\1REDACTED', obj)
        return obj
    if isinstance(obj, list):
        return [redact(x) for x in obj]
    if isinstance(obj, dict):
        return {k: redact(v) for k, v in obj.items()}
    return obj

data = json.dumps(redact(msgs), ensure_ascii=False).replace('</', '<\\/')
updated = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3, minutes=30))).strftime('%Y-%m-%d %H:%M')
cat_options = ''.join(f'<option>{c} ({n})</option>' for c, n in cats.most_common())
tag_chips = ''.join(f'<button type="button" class="chip" data-tag="{t}">{t} ({n})</button>' for t, n in tags.most_common(24))

html = '''<!doctype html>
<html lang="fa" dir="rtl"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0f1115">
<title>آرشیو کانال HK plus</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;700;900&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;font-family:Vazirmatn,Tahoma,sans-serif;-webkit-tap-highlight-color:transparent}
html{-webkit-text-size-adjust:100%;text-size-adjust:100%}
html,body{width:100%;max-width:100%;overflow-x:hidden;overflow-x:clip}
body{margin:0;background:#0f1115;color:#f2f3f5;line-height:1.9;overflow-wrap:anywhere;word-break:break-word;position:relative}
.wrap,.controls,.controls>*,.row,.row>*,.chips,#list,.card,.card>*,.meta,.meta>*,.gh,.gh>*,footer{min-width:0;max-width:100%}
img,video,iframe,table,pre,code{max-width:100%}pre{overflow-x:auto;white-space:pre-wrap}
.wrap{width:100%;max-width:1100px;margin:auto;padding:20px;padding-left:max(20px,env(safe-area-inset-left));padding-right:max(20px,env(safe-area-inset-right))}
h1{font-size:clamp(22px,6vw,28px);line-height:1.5;margin:8px 0;overflow-wrap:anywhere}
h3{overflow-wrap:anywhere;line-height:1.7}
.sub{color:#aeb6c2;overflow-wrap:anywhere}
.controls{position:sticky;top:0;background:rgba(15,17,21,.94);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);padding:12px 0;z-index:5;display:grid;grid-template-columns:minmax(0,1fr);gap:10px;min-width:0}
input,select{width:100%;max-width:100%;min-width:0;min-height:48px;padding:12px;border-radius:12px;border:1px solid #333;background:#171b22;color:#fff;font-size:16px}
.row{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;min-width:0}
.chips{display:flex;flex-wrap:wrap;gap:8px;min-width:0;max-width:100%}
.chip{border:1px solid #3a4250;background:#171b22;color:#fff;border-radius:999px;padding:6px 14px;min-height:40px;font-size:14px;cursor:pointer;touch-action:manipulation;flex:0 0 auto}
.chip.on{background:#f5c518;color:#111;border-color:#f5c518;font-weight:700}
.card{background:#171b22;border:1px solid #2a303b;border-radius:16px;padding:16px;margin:14px 0;min-width:0;max-width:100%;overflow:hidden}
.meta{display:flex;flex-wrap:wrap;gap:8px;align-items:center;color:#aeb6c2;font-size:13px}
.badge{background:#232936;border-radius:999px;padding:2px 10px;overflow-wrap:anywhere}
.real{font-weight:900}.hi{color:#4ade80}.mid{color:#f5c518}.lo{color:#f87171}
.text{white-space:pre-wrap;overflow-wrap:anywhere;word-break:break-word;margin:10px 0;min-width:0;max-width:100%}
a{color:#7cc4ff;overflow-wrap:anywhere;word-break:break-word;min-width:0;max-width:100%}
.url{display:block;direction:ltr;text-align:left;unicode-bidi:isolate;font-size:13px;line-height:1.7;margin-top:6px;overflow-wrap:anywhere;word-break:break-all;min-width:0;max-width:100%}
.ltr{direction:ltr;unicode-bidi:isolate}
.tag{background:none;border:0;padding:4px 2px;cursor:pointer;color:#f5c518;font-size:15px;touch-action:manipulation;overflow-wrap:anywhere}
.gh{background:#101820;border-right:4px solid #4ade80;padding:10px 14px;border-radius:10px;margin:10px 0;overflow-wrap:anywhere;min-width:0}
.more{display:block;width:100%;min-height:52px;margin:18px 0;border:1px solid #3a4250;border-radius:14px;background:#f5c518;color:#111;font-size:16px;font-weight:700;cursor:pointer;touch-action:manipulation}
.more[hidden]{display:none}
footer{color:#8b93a1;text-align:center;padding:30px 10px;padding-bottom:max(30px,env(safe-area-inset-bottom))}
@media(max-width:700px){
 .wrap{padding:14px;padding-left:max(14px,env(safe-area-inset-left));padding-right:max(14px,env(safe-area-inset-right))}
 .controls{position:static;background:transparent;-webkit-backdrop-filter:none;backdrop-filter:none;padding:8px 0}
 .row{grid-template-columns:minmax(0,1fr)}
 .chips{flex-wrap:nowrap;overflow-x:auto;-webkit-overflow-scrolling:touch;padding-bottom:6px;scrollbar-width:none}
 .chips::-webkit-scrollbar{display:none}
 .card{padding:13px;border-radius:14px;margin:11px 0}
 .text,.gh{font-size:15px;line-height:1.85}
}
</style></head><body><div class="wrap">
<h1>آرشیو کانال HK plus حسین بینوشا</h1>
<div class="sub">__COUNT__ پیام از <span class="ltr">@hkazaziplus</span> · آخرین به‌روزرسانی: __UPDATED__ تهران · درصد واقعیت برآوردی و بر اساس متن/لینک است، نه حکم قطعی.</div>
<div class="controls">
<input id="q" type="search" inputmode="search" autocomplete="off" placeholder="سرچ در متن، عنوان، تگ، لینک...">
<div class="row"><select id="cat"><option value="">همه کتگوری‌ها</option>__CATS__</select>
<select id="real"><option value="">همه درصدها</option><option value="80">واقعیت ۸۰٪ به بالا</option><option value="50">۵۰ تا ۷۹٪</option><option value="0">زیر ۵۰٪</option></select>
<select id="kind"><option value="">همه نوع‌ها</option><option value="x">فقط دارای لینک X</option><option value="gh">فقط دارای گیت‌هاب</option><option value="offer">فقط آفر و رایگان</option></select></div>
<div class="chips" id="tags">__TAGS__</div>
<div class="sub" id="count"></div></div>
<div id="list"></div>
<button type="button" class="more" id="more" hidden>نمایش پیام‌های بیشتر</button>
<footer>فونت وزیرمتن، به یاد صابر راستی‌کردار</footer></div>
<script>
const DATA=__DATA__;
const PAGE=30;
let activeTag='',shown=PAGE,rows=[];
const $=id=>document.getElementById(id);
function esc(s){return String(s||'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function brk(s){return String(s||'').split(/(\s+)/).map(part=>part.length>24?part.match(/.{1,12}/g).map(esc).join('\u200b'):esc(part)).join('')}
function card(m){return `<article class="card">
  <div class="meta"><span class="badge">#${m.id}</span><span class="badge">${esc(m.category)}</span><span class="ltr">${esc((m.date||'').slice(0,10))}</span>
  <span class="real ${m.reality>=80?'hi':m.reality>=50?'mid':'lo'}">واقعیت: ${m.reality}٪</span><a href="${esc(m.url)}" target="_blank" rel="noopener">پیام تلگرام</a></div>
  <h3>${brk(m.title)}</h3><div class="text">${brk(m.text||'[پیام مدیایی بدون متن]')}</div>
  <div class="sub">مبنای درصد: ${brk(m.reality_reason)}</div>
  ${(m.github||[]).map(g=>`<div class="gh"><b>گیت‌هاب:</b> <a href="${esc(g.url)}" target="_blank" rel="noopener">${brk(g.repo)}</a> ${g.stars?'· ⭐ '+g.stars.toLocaleString('fa-IR'):''} · ${brk(g.status)}<br>${brk(g.summary)}</div>`).join('')}
  ${(m.x_posts||[]).map(p=>`<div class="gh" style="border-color:#7cc4ff"><b>پست X</b> ${p.author?'<span class="ltr">@'+brk(p.author)+'</span>':''} · ${brk(p.status)}<br>${brk(p.summary)}<a class="url" href="${esc(p.url)}" target="_blank" rel="noopener">${brk(p.url)}</a></div>`).join('')}
  <div>${(m.tags||[]).map(t=>`<button type="button" class="tag" data-tag="${esc(t)}">#${brk(t)}</button>`).join(' ')}</div></article>`}
function paint(){
 const visible=rows.slice(0,shown);
 $('list').innerHTML=visible.map(card).join('');
 $('count').textContent=rows.length+' پیام پیدا شد'+(rows.length>visible.length?' · '+visible.length+' نمایش داده شده':'');
 $('more').hidden=rows.length<=shown;
}
function render(){
 const q=$('q').value.trim().toLowerCase(),cat=$('cat').value.replace(/ \\(\\d+\\)$/,''),real=$('real').value,kind=$('kind').value;
 rows=DATA.filter(m=>{
  const blob=(m.title+' '+m.text+' '+m.category+' '+(m.tags||[]).join(' ')+' '+(m.links||[]).join(' ')+' '+(m.x_posts||[]).map(p=>(p.author||'')+' '+p.summary).join(' ')).toLowerCase();
  if(q&&!blob.includes(q))return false; if(cat&&m.category!==cat)return false;
  if(activeTag&&!(m.tags||[]).includes(activeTag))return false;
  if(real==='80'&&m.reality<80)return false; if(real==='50'&&(m.reality<50||m.reality>=80))return false; if(real==='0'&&m.reality>=50)return false;
  if(kind==='x'&&!(m.x_links||[]).length)return false; if(kind==='gh'&&!(m.github||[]).length)return false; if(kind==='offer'&&m.category!=='آفر و رایگان')return false;
  return true}).slice().reverse();
 shown=PAGE;paint();
}
function setTag(t){activeTag=activeTag===t?'':t;document.querySelectorAll('.chip').forEach(c=>c.classList.toggle('on',c.dataset.tag===activeTag));render()}
document.querySelectorAll('.chip').forEach(c=>c.onclick=()=>setTag(c.dataset.tag));
$('list').addEventListener('click',e=>{const b=e.target.closest('.tag');if(b)setTag(b.dataset.tag)});
$('more').onclick=()=>{shown+=PAGE;paint()};
let timer;$('q').addEventListener('input',()=>{clearTimeout(timer);timer=setTimeout(render,150)});
['cat','real','kind'].forEach(id=>$(id).addEventListener('change',render));
render();
</script></body></html>'''

html = (html.replace('__COUNT__', str(len(msgs)))
            .replace('__UPDATED__', updated)
            .replace('__CATS__', cat_options)
            .replace('__TAGS__', tag_chips)
            .replace('__DATA__', data))
assert not re.search(r'sk-[A-Za-z0-9_-]{8,}', html), 'secret pattern in output'
open(f'{BASE}/index.html', 'w').write(html)
print(len(html))
