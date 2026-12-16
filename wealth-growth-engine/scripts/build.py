from pathlib import Path
import json
p=Path(__file__).resolve().parents[1]
seed=json.loads((p/'data/seed.json').read_text())
(p/'index.html').write_text((p/'template.html').read_text().replace('/*ENGINE*/',(p/'engine.js').read_text()).replace('/*SEED*/',json.dumps(seed).replace('<','\\u003c')))
