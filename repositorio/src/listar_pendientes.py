#!/usr/bin/env python3
"""Lista cada marca ⟦COMPLETAR: ...⟧ con archivo y linea. Uso: python listar_pendientes.py RAIZ [--md PENDIENTES.md]"""
import sys, re
from pathlib import Path
raiz = Path(sys.argv[1]); md = sys.argv[sys.argv.index("--md") + 1] if "--md" in sys.argv else None
filas = []
for p in sorted(raiz.rglob("*")):
    if p.is_file() and p.suffix.lower() in {".md", ".csv", ".txt", ".sh"} and p.name not in ("PENDIENTES.md", "LEEME_PRIMERO.md"):
        for i, l in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            for m in re.finditer(r"⟦COMPLETAR:([^⟧]*)⟧", l):
                filas.append((str(p.relative_to(raiz)), i, m.group(1).strip().replace("|", "/")))
print(f"{len(filas)} pendientes en {len({f[0] for f in filas})} archivos")
if md:
    out = ["# Lugares que debes completar", "", "Busca `COMPLETAR` (Ctrl+F) en cada archivo.", "", "| # | Archivo | Línea | Qué va ahí |", "|---|---|---|---|"]
    out += [f"| {k} | `{a}` | {b} | {c} |" for k, (a, b, c) in enumerate(filas, 1)]
    Path(md).write_text("\n".join(out) + "\n", encoding="utf-8")
