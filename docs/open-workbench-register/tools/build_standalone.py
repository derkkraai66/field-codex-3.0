#!/usr/bin/env python3
"""Bundle the same local site into a single self-contained HTML file."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
output=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/"Open-Workbench-Onderzoeksregister-v0.1.html"
html=(ROOT/"index.html").read_text(encoding="utf-8")
css=(ROOT/"assets/style.css").read_text(encoding="utf-8")
data=(ROOT/"data/register.js").read_text(encoding="utf-8")
app=(ROOT/"assets/app.js").read_text(encoding="utf-8")
html=html.replace('<link rel="stylesheet" href="assets/style.css">','<style>\n'+css+'\n</style>')
html=html.replace('<script defer src="data/register.js"></script>','<script>\n'+data+'\n</script>')
html=html.replace('<script defer src="assets/app.js"></script>','')
html=html.replace('<a href="data/register.json">Gegevensbestand</a>','<a href="#sources" data-download-register>Gegevensbestand</a>')
html=html.replace('De volledige inhoud is te lezen in <a href="data/register.json">register.json</a>.','Open het ZIP-pakket om register.json rechtstreeks te lezen.')
html=html.replace('</body>','<script>\n'+app+'\n</script>\n</body>')
output.write_text(html,encoding="utf-8")
print(output)
