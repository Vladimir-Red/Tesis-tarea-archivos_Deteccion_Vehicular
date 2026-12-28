#!/usr/bin/env python3
"""SHA-256 de cada archivo de datos/crudos/ y de cada miembro de los .zip. Solo lee.
Uso: python src/B3_hashes.py --crudos datos/crudos --salida evidencias/B3_hashes_crudos.txt"""
import argparse, hashlib, zipfile, datetime
from pathlib import Path
def sha(fh):
    h = hashlib.sha256()
    for b in iter(lambda: fh.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
ap = argparse.ArgumentParser()
ap.add_argument("--crudos", default="datos/crudos"); ap.add_argument("--salida", default="evidencias/B3_hashes_crudos.txt")
a = ap.parse_args(); raiz = Path(a.crudos)
L = [f"# SHA-256 de datos crudos | generado (UTC): {datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')}", "# sha256  ruta"]
n = 0
for p in sorted(x for x in raiz.rglob("*") if x.is_file() and x.name != "LEEME.md"):
    with open(p, "rb") as fh: L.append(f"{sha(fh)}  {p.relative_to(raiz)}"); n += 1
    if p.suffix.lower() == ".zip":
        with zipfile.ZipFile(p) as z:
            for i in sorted(z.infolist(), key=lambda i: i.filename):
                if not i.is_dir():
                    with z.open(i) as fh: L.append(f"{sha(fh)}  {p.relative_to(raiz)}::{i.filename}"); n += 1
Path(a.salida).parent.mkdir(parents=True, exist_ok=True)
Path(a.salida).write_text("\n".join(L) + "\n", encoding="utf-8")
print(n, "hashes en", a.salida)
