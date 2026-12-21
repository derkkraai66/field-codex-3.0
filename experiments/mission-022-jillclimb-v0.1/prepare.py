"""Populate the one compressed dependency in a Git clone. No network access."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

BASE = Path(__file__).resolve().parent
ARCHIVE = 'Mission-022-jillclimb-v0.1.zip'
MEMBER = 'Mission-022-jillclimb-v0.1/engine/engine_bg.wasm'
TARGET = BASE / 'study' / 'engine' / 'engine_bg.wasm'
EXPECTED_ZIP = 'c355b0111136ee4e88e5aba57b4a51be438e8e69655105a9c83b0bd960949448'
EXPECTED_WASM = 'ef0dad15fecfea83e2705c4b386774db8ad90fc8037660dbab40f63ae5edd3df'

def verify(data, expected, label):
    if sha256(data).hexdigest() != expected:
        raise SystemExit('Checksum mismatch for ' + label)

def main():
    if not TARGET.exists():
        archive = BASE / ARCHIVE
        verify(archive.read_bytes(), EXPECTED_ZIP, ARCHIVE)
        with ZipFile(archive) as source:
            data = source.read(MEMBER)
        verify(data, EXPECTED_WASM, MEMBER)
        with TARGET.open('xb') as f:
            f.write(data)
    verify(TARGET.read_bytes(), EXPECTED_WASM, TARGET.name)
    print('Verified study/engine/engine_bg.wasm')

if __name__ == '__main__':
    main()
