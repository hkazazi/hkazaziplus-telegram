import json,re,collections
from urllib.parse import urlparse,parse_qsl,urlencode,urlunparse
RAW='/home/hatch/workspace/hkazaziplus-archive/data/raw-messages.json'
OUT='/home/hatch/workspace/hkazaziplus-archive/data/messages.json'
GH=json.load(open('/home/hatch/workspace/hkazaziplus-archive/data/github-summaries.json')) if __import__('os').path.exists('/home/hatch/workspace/hkazaziplus-archive/data/github-summaries.json') else {}
CATS=[
 ("آفر و رایگان",r"رایگان|free|آفر|offer|credit|کوپن|coupon|تخفیف|discount|پرومو|promo|اشتراک.*ماه|پلن پرو|unlimited|نامحدود"),
 ("ترید و بازار",r"ترید|trading|polymarket|بازار|سهام|s&p|بیت|کریپتو|crypto|چارت|chart|backtest|بک.?تست|نقدینگی|hedge fund"),
 ("ویدیو و محتوا",r"ویدیو|video|یوتیوب|youtube|شورتز|shorts|ریلز|reels|تدوین|edit|موشن|seedance|زیرنویس|caption|thumbnail|تامبنیل"),
 ("مدل و LLM",r"llm|مدل|model|qwen|deepseek|gemma|llama|gpt|claude|gemini|mistral|توکن|token|inference|لوکال|local ai|ollama|gguf|quant"),
 ("ایجنت و کدنویسی",r"ایجنت|agent|claude code|codex|cursor|کدنویسی|coding|پرامپت|prompt|mcp|skill|اسکیل|github|گیت.?هاب|open.?source|متن.?باز"),
 ("ابزار و سرویس",r"ابزار|tool|سایت|اپلیکیشن|app|api|سرویس|پلتفرم|دانلود|download"),
 ("آموزش",r"آموزش|دوره|course|tutorial|یادگیری|learn|workshop|کلاس"),
 ("خبر فناوری",r"خبر|معرفی کرد|منتشر|launch|released|announc|breaking|رونمایی"),
]
TAGKEYS=["Claude","Claude Code","Codex","Cursor","Qwen","DeepSeek","Gemini","GPT","Llama","Mistral","Ollama","MCP","GitHub","YouTube","Instagram","X","Polymarket","TradingView","TTS","LLM","ایجنت","پرامپت","رایگان","متن‌باز","ویدیو","شورتز","ترید","API","لوکال","آموزش","آفر"]
def clean_url(u):
 u=u.rstrip('.,،)]}')
 p=urlparse(u)
 q=[(k,v) for k,v in parse_qsl(p.query) if k.lower() not in ('token','mcp_token','key','fbclid','igsh','s','a','ref') and not k.startswith('utm_')]
 return urlunparse(p._replace(query=urlencode(q)))
def redact(t):
 return re.sub(r'([?&](?:token|mcp_token|key)=)[^&\s]+',r'\1REDACTED',t or '')
msgs=json.load(open(RAW)); out=[]
for x in msgs:
 text=redact(x.get('text') or '')
 prev=x.get('link_preview') or {}
 blob=(text+' '+(prev.get('title') or '')+' '+(prev.get('description') or '')).lower()
 urls=[clean_url(u) for u in re.findall(r'https?://[^\s<>"\')]+',text)]
 urls=list(dict.fromkeys(urls))
 xlinks=[u for u in urls if urlparse(u).netloc in ('x.com','www.x.com','twitter.com','www.twitter.com')]
 gh=[]
 for u in urls:
  m=re.match(r'https://github\.com/([^/]+)/([^/?#]+)',u)
  if m:
   repo=f"{m.group(1)}/{m.group(2)}"
   info=GH.get(repo.lower(),{})
   gh.append({"repo":repo,"url":f"https://github.com/{repo}","summary":info.get('summary_fa','خلاصه ریپو هنوز ثبت نشده؛ لینک را باز کن.'),"stars":info.get('stars'),"status":info.get('status','نامشخص')})
 cat="سایر"
 for name,pat in CATS:
  if re.search(pat,blob,re.I): cat=name; break
 if cat=="سایر" and any('instagram.com' in u for u in urls): cat="اینستاگرام"
 elif cat=="سایر" and xlinks: cat="لینک X"
 elif cat=="سایر" and re.search(r'لپ.?تاپ|گوشی|سخت.?افزار|gpu|rtx|macbook|کامپیوتر',blob,re.I): cat="سخت‌افزار"
 elif cat=="سایر" and len(text)<80: cat="شخصی و روزمره"
 if not text: cat="مدیا بدون متن"
 tags=[t for t in TAGKEYS if t.lower() in blob]
 if xlinks and 'X' not in tags: tags.append('X')
 if gh and 'GitHub' not in tags: tags.append('GitHub')
 # reality heuristic
 score=55; reasons=[]
 if gh and all(g['status']=='موجود' for g in gh): score=90; reasons.append('ریپوی گیت‌هاب موجود و خوانده شد')
 elif gh: score=35; reasons.append('لینک گیت‌هاب بررسی شد ولی ریپو موجود/قابل‌خواندن نبود')
 elif prev.get('title'): score=65; reasons.append('پیش‌نمایش لینک در تلگرام موجود است، ولی ادعای داخلش مستقل راستی‌آزمایی نشده')
 if re.search(r'رایگان|free|unlimited|نامحدود|آفر|offer|credit|\$\d|دلار|درآمد|earn|monetiz',blob,re.I):
  score=min(score,45); reasons.append('ادعای رایگان/آفر/درآمد دارد؛ شرایط و تاریخ انقضا باید در منبع چک شود')
 if re.search(r'guarantee|تضمینی|100%|٪۱۰۰|بدون ریسک|risk.?free|while i slept|در خواب',blob,re.I):
  score=min(score,25); reasons.append('ادعای قطعی/درآمدی اغراق‌آمیز در متن دیده می‌شود')
 if xlinks and not gh: reasons.append('منبع اصلی پست X است؛ صرف وجود توییت، درستی ادعا را ثابت نمی‌کند')
 if not text: score=50; reasons=['پیام مدیایی بدون متن؛ ادعایی برای سنجش نیست']
 if not reasons: reasons.append('بر اساس متن پیام و لینک‌هایش؛ راستی‌آزمایی مستقل انجام نشده')
 title=(prev.get('title') or text.split('\n')[0] if text else 'پیام مدیایی')[:140]
 out.append({"id":x['id'],"date":x['date'],"url":x['url'],"type":x['type'],"title":title,"text":text,"category":cat,"tags":tags,"links":urls,"x_links":xlinks,"github":gh,"reality":score,"reality_reason":"؛ ".join(reasons),"views":x.get('views'),"forwarded":bool(x.get('is_forwarded'))})
json.dump(out,open(OUT,'w'),ensure_ascii=False,indent=1)
print(len(out)); print(collections.Counter(o['category'] for o in out))
print('x msgs',sum(bool(o['x_links']) for o in out),'gh msgs',sum(bool(o['github']) for o in out))
