"""Reassemble and verify the original archives. Requires a local copy of evidence/."""
from pathlib import Path
import hashlib, shutil, sys, zipfile, tempfile
root = Path(__file__).resolve().parent
selected = set(sys.argv[1:] or ['01','02','03','04','05','06'])
if selected - {'01','02','03','04','05','06'}:
    sys.exit('Use two-digit experiment numbers, e.g. python unpack.py 02 06')
for line in (root/'SHA256SUMS').read_text().splitlines():
    digest, name = line.split()
    if name[7:9] not in selected:
        continue
    dest = root/'unpacked'/Path(name).stem
    if dest.exists():
        sys.exit(f'{dest} already exists. Move it before unpacking again.')
    parts = sorted((root/'evidence').glob(name+'*'))
    with tempfile.TemporaryFile() as f:
        for path in parts:
            with path.open('rb') as src:
                shutil.copyfileobj(src, f)
        f.seek(0)
        if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
            sys.exit(f'Incomplete or changed package: {name}')
        f.seek(0)
        with zipfile.ZipFile(f) as z:
            dest.mkdir(parents=True)
            z.extractall(dest)
            print(f'{name} verified, {len(z.namelist())} entries extracted to {dest}')
