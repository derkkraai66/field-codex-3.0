from shape import *
from pathlib import Path
a=read('A440')[80:];b=read('D51')
D=[]
for x,y in zip(a,b):
    D.append([coords(x),coords(y),coords(x^y),route(x),route(y)])
Path('OW-ERT-04.html').write_text(Path('template.html').read_text().replace('FRAMES',json.dumps(D,separators=(',',':'))))
