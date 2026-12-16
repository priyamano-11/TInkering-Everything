"""Restore the source-backed seed data embedded in the published application."""
import json, pathlib
P=pathlib.Path(__file__).resolve().parents[1]
s=(P/'index.html').read_text().split('const SEED=',1)[1].split(';</script><script>',1)[0]
(P/'data/seed.json').write_text(json.dumps(json.loads(s),indent=2))
