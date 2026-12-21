"""Optional raw n8n status export for this isolated profile."""
import sqlite3,json,sys
from pathlib import Path
p=Path(sys.argv[2])
db=sqlite3.connect('file:'+sys.argv[1]+'?mode=ro',uri=True)
db.row_factory=sqlite3.Row
rows=[dict(r) for r in db.execute("select id,workflowId,status,startedAt,stoppedAt from execution_entity where workflowId='OW022LocalRun001' order by id")]
(p/'engine.json').write_text(json.dumps(rows,indent=2))
