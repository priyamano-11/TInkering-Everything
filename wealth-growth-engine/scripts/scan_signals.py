"""Read configured RSS/Atom feeds and add unverified title-based signal candidates."""
import argparse,datetime,email.utils,hashlib,json,pathlib,re,urllib.request,xml.etree.ElementTree as ET
P=pathlib.Path(__file__).resolve().parents[1]
RULES={'Acquisition':r'\b(acquir\w*|merger|acquisition|joins|strategic partnership)\b','Leadership':r'\b(appoint\w*|names|hires|chief operating officer|chief executive officer)\b','Expansion':r'\b(expand\w*|recruit\w*|new office|advisor team)\b','Technology':r'\b(artificial intelligence|AI|technology|automation|digital platform)\b'}
def detect(title):return next((k for k,p in RULES.items() if re.search(p,title,re.I)),None)
def scan(d,feed,xml):
 root=ET.fromstring(xml);count=0
 for item in root.findall('.//item')+root.findall('.//{*}entry'):
  def get(*names):
   for n in names:
    e=item.find(n)
    if e is not None:return (e.text or e.get('href') or '').strip()
   return ''
  title=get('title','{*}title');url=get('link','{*}link');raw=get('pubDate','{*}published','{*}updated');typ=detect(title)
  if not typ or not url.startswith(('https://','http://')) or not raw:continue
  try:
   try:date=email.utils.parsedate_to_datetime(raw).date().isoformat()
   except Exception:date=datetime.datetime.fromisoformat(raw.replace('Z','+00:00')).date().isoformat()
  except Exception:continue
  for f in d['firms']:
   if feed.get('account_id') and f['id']!=feed['account_id']:continue
   aliases=feed.get('aliases',[]) if feed.get('account_id') else [f['name']]
   if not any(re.search(r'\b'+re.escape(a)+r'\b',title,re.I) for a in aliases if a):continue
   id=hashlib.sha256((f['id']+url).encode()).hexdigest()[:16];signals=f.setdefault('signals',[])
   if any(s.get('url')==url for s in signals):continue
   signals.append(dict(id=id,date=date,type=typ,headline=title,url=url,verified=False));count+=1
 return count
def main():
 a=argparse.ArgumentParser();a.add_argument('--input',default=str(P/'data/seed.json'));a.add_argument('--feeds',default=str(P/'data/feeds.json'));a.add_argument('--output',default=str(P/'data/refresh.json'));args=a.parse_args();d=json.loads(pathlib.Path(args.input).read_text());feeds=json.loads(pathlib.Path(args.feeds).read_text());n=0
 for f in feeds:
  try:
   req=urllib.request.Request(f['url'],headers={'User-Agent':'WealthRadar/2.0 research'});n+=scan(d,f,urllib.request.urlopen(req,timeout=30).read())
  except Exception as e: print('Feed failed:',f['url'],e)
 d['asOf']=max(d['asOf'],datetime.date.today().isoformat());pathlib.Path(args.output).write_text(json.dumps(d,indent=2));print(n,'new unreviewed candidates')
if __name__=='__main__':main()
