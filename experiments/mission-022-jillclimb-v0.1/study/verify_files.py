"""Offline byte consistency check. The manifest is not a digital signature."""
from pathlib import Path
import hashlib
base=Path(__file__).resolve().parent
items=(base/'SHA256SUMS').read_text(encoding='ascii').splitlines()
for line in items:
    desired,name=line.split('  ',1)
    p=(base/name).resolve()
    if base not in p.parents or hashlib.sha256(p.read_bytes()).hexdigest()!=desired:
        raise ValueError(name)
print(len(items),'files checked successfully')
