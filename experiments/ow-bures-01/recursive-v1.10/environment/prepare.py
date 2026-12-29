"""Install the recorded Rocq toolchain in a new private directory on Debian amd64.

Run in an unprivileged, disposable workspace. Pass an optional cache with the
two InRelease and Packages.xz files and the 27 .deb files (see README).
"""
from pathlib import Path
import argparse, csv, hashlib, lzma, os, shutil, subprocess

HERE = Path(__file__).resolve().parent
SNAP = "https://snapshot.debian.org/archive/debian/"
INDEX = "main/binary-amd64/Packages.xz"
# Historical Debian snapshots. Authenticate InRelease with Debian's local keys.
PINS = [
    ("forky", "20261224T190000Z", "c9326d31adf3805aa8867e25e8b973eedddeb8a1ca09ec2a80a927ab12ce285c"),
    ("sid", "20261220T120000Z", "793e547c4ab00dbf29e51a776d38146867712913a70310dbe2f461ad6db9c957"),
]
KEYRING = "/usr/share/keyrings/debian-archive-keyring.gpg"


def fetch(out, cache, name, urls, digest):
    def matches(path):
        return path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == digest
    if cache:
        path = cache / name
        if not matches(path):
            raise SystemExit("Missing or invalid cache entry " + name)
        return path
    path = out / name
    for url in urls:
        result = subprocess.run(["curl", "-q", "--proto", "=https", "--proto-redir", "=https",
                                 "--max-time", "180", "--retry", "1", "-fsSL", "-o", str(path), url])
        if result.returncode == 0 and matches(path):
            return path
    raise SystemExit("Download or hash failure for " + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--offline-cache", type=Path)
    a = parser.parse_args()
    root = a.directory.resolve()
    root.mkdir(mode=0o700, exist_ok=False)
    out = root / "downloads"
    out.mkdir()
    packages = list(csv.reader((HERE / "debian-packages.tsv").read_text().splitlines(), delimiter="\t"))
    if len(packages) != 27 or len({p[0] for p in packages}) != 27:
        raise SystemExit("Wrong package inventory")
    wanted = {p[0] for p in packages}
    sources = {}
    for suite, date, pin in PINS:
        base = SNAP + date + "/dists/" + suite + "/"
        signed = fetch(out, a.offline_cache, suite + "-InRelease", [base + "InRelease"], pin)
        release = out / (suite + "-Release")
        subprocess.run(["sqv", "--keyring", KEYRING, "--cleartext", "--output",
                        str(release), str(signed)], check=True)
        checksums = [line.split()[0] for line in release.read_text().splitlines()
                     if line.endswith(" " + INDEX) and len(line.split()[0]) == 64]
        if len(checksums) != 1:
            raise SystemExit("Missing or ambiguous index hash")
        idx = fetch(out, a.offline_cache, suite + "-Packages.xz", [base + INDEX], checksums[0])
        with lzma.open(idx, "rt", encoding="utf-8") as stream:
            entry = {}
            for line in stream:
                if not line.strip():
                    if entry.get("Package") in wanted:
                        key = tuple(entry[field] for field in ("Package","Version","Filename","Size","SHA256"))
                        sources.setdefault(key, date)
                    entry = {}
                elif not line.startswith(" ") and ": " in line:
                    key, value = line.rstrip().split(": ", 1) if ": " in line.rstrip() else ("","")
                    entry[key] = value
    files = []
    for row in packages:
        if tuple(row) not in sources:
            raise SystemExit("No signed index entry for " + row[0])
        name, version, path, size, digest = row
        urls = ["https://deb.debian.org/debian/" + path, SNAP + sources[tuple(row)] + "/" + path]
        file = fetch(out, a.offline_cache, Path(path).name, urls, digest)
        if file.stat().st_size != int(size):
            raise SystemExit("Size mismatch for " + name)
        files.append(file)
        print("verified", name, version, flush=True)
    prefix = root / "prefix"
    for file in files:
        subprocess.run(["dpkg-deb", "-x", str(file), str(prefix)], check=True)
    # Invoke the unmodified binaries through their packaged dynamic loader.
    rt = prefix / "usr/lib/x86_64-linux-gnu/ocaml/5.5.2/rocq-runtime"
    (rt / "rocqworker").rename(rt / "rocqworker.debian")
    bin_dir = root / "bin"
    bin_dir.mkdir()
    for src, dst in [("worker", rt / "rocqworker"), ("tool", bin_dir / "tool")]:
        shutil.copyfile(HERE / src, dst)
        dst.chmod(0o755)
    for name in "rocq rocqchk coqchk coqc coqtop coqdep ocamlfind".split():
        (bin_dir / name).symlink_to("tool")
    shutil.copyfile(HERE / "activate.sh", root / "activate.sh")
    print("READY", root / "activate.sh")


if __name__ == "__main__":
    main()
