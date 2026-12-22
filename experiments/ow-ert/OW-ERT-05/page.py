from run import *
import base64,json
from pathlib import Path
sel=[604,721]+[int(r['seed']) for r in csv.DictReader(open('screen.csv')) if r['X7a']]
data={}
for seed in sel:
 h=np.load('data/%s.npz'%seed)['H']
 x=(h+2).astype(np.uint8).reshape(-1,3)
 data[seed]=base64.b64encode((x[:,0]+5*x[:,1]+25*x[:,2]).tobytes()).decode()
Path('OW-ERT-05.html').write_text(Path('template.html').read_text().replace('DATAHERE',json.dumps(data)))
