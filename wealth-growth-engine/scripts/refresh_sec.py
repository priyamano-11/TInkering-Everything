"""Normalize official SEC roster CSV/ZIP or normalized CSV. Standard library only."""
import argparse,csv,io,json,re,zipfile,urllib.request,pathlib,datetime
P=pathlib.Path(__file__).resolve().parents[1]
SOURCE='https://www.sec.gov/data-research/sec-markets-data/information-about-registered-investment-advisers-exempt-reporting-advisers'
def norm(s):return re.sub(r'[^a-z0-9]','',s.lower())
def pick(row,*keys):
 for k in keys:
  x=row.get(norm(k),'')
  if x and str(x).strip():return str(x).strip()
 return ''
def number(x):
 try:return float(x.replace(',','').replace('$',''))
 except (ValueError,AttributeError):return None
def rows(raw):
 if raw[:2]==b'PK':
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   files=[n for n in z.namelist() if n.lower().endswith('.csv')]
   if not files:raise ValueError('No CSV in ZIP')
   raw=z.read(max(files,key=lambda n:z.getinfo(n).file_size))
 try:text=raw.decode('utf-8-sig')
 except UnicodeDecodeError:text=raw.decode('cp1252')
 reader=csv.DictReader(io.StringIO(text)); print('Detected fields:',reader.fieldnames)
 for r in reader:yield {norm(k):v for k,v in r.items() if k}
def normalize(raw,asof,source,limit):
 out={}
 for r in rows(raw):
  crd=pick(r,'CRD','CRD Number','Firm CRD Number','1E1','Firm CRD #'); name=pick(r,'Name','Firm Name','Primary Business Name','Legal Name','1A','1B1','Primary Business Name (1B1)')
  aum=number(pick(r,'Regulatory AUM','Total RAUM','Total Regulatory Assets Under Management','5F2c','5F(2)(c)','Total Assets Under Management'))
  clients=number(pick(r,'clients','Individual Clients','Individual Client Count')); advisors=number(pick(r,'Advisors','5B1','5B(1)','Investment Adviser Representatives','Number of employees who perform investment advisory functions'))
  bn=number(pick(r,'aum_billion','aum_bn')); bn=bn if bn is not None else aum/1e9 if aum is not None else None
  if not crd.isdigit() or not name or bn is None or bn<.1:continue
  country=pick(r,'Country','Main Office Country','1F1 Country')
  if country and country.upper() not in ('US','USA','UNITED STATES','UNITED STATES OF AMERICA'):continue
  state=pick(r,'State','Main Office State','1F1 State')
  if not country and state.upper() not in 'AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC PR'.split():continue
  planning=pick(r,'5G1','5G(1)','Financial Planning Services').lower() in ('y','yes','true','1')
  if not planning and not (clients and clients>=100):continue
  out[crd]=dict(id='crd-'+crd,crd=crd,name=name,state=state,aum=round(bn,4),clients=int(clients) if clients is not None else None,advisors=int(advisors) if advisors is not None else None,source=source,asOf=asof,status='Unknown',relationship='Unknown',signals=[])
 if not out:raise ValueError('No qualifying rows. Check detected headers; use canonical CSV with crd,name,state,aum_billion,clients,advisors or map roster columns. No fabricated fallback.')
 return dict(asOf=asof,firms=sorted(out.values(),key=lambda x:-x['aum'])[:limit])
def main():
 a=argparse.ArgumentParser();a.add_argument('input');a.add_argument('--as-of',required=True);a.add_argument('--limit',type=int,default=150);a.add_argument('--user-agent',default='');a.add_argument('--output',default=str(P/'data/refresh.json'));args=a.parse_args();datetime.date.fromisoformat(args.as_of)
 if args.input.startswith('https://'):
  if not args.user_agent: a.error('Supply descriptive --user-agent with contact email for SEC requests')
  req=urllib.request.Request(args.input,headers={'User-Agent':args.user_agent});raw=urllib.request.urlopen(req,timeout=60).read();source=args.input
 else:raw=pathlib.Path(args.input).read_bytes();source=SOURCE
 d=normalize(raw,args.as_of,source,args.limit);pathlib.Path(args.output).write_text(json.dumps(d,indent=2));print('Wrote',len(d['firms']),'firm records')
if __name__=='__main__':main()
