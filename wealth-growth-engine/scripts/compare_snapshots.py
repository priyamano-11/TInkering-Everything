"""Attach comparable CRD-level historical changes to a normalized snapshot."""
import argparse,json,pathlib
p=argparse.ArgumentParser();p.add_argument('current');p.add_argument('previous');p.add_argument('--output',required=True);a=p.parse_args();c=json.loads(pathlib.Path(a.current).read_text());old=json.loads(pathlib.Path(a.previous).read_text());prev={f.get('crd'):f for f in old['firms'] if f.get('crd')};
for f in c['firms']:
 r=prev.get(f.get('crd'))
 if not r:continue
 for field in ['aum','advisors','clients']:
  if f.get(field) is not None and r.get(field) not in [None,0]:f[field+'ChangePct']=round((f[field]/r[field]-1)*100,2)
 f['comparisonAsOf']=old['asOf']
pathlib.Path(a.output).write_text(json.dumps(c,indent=2))
