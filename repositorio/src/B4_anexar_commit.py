#!/usr/bin/env python3
"""Agrega fecha de ejecucion y commit al CSV bruto del artefacto sin alterar sus columnas.
Uso: python src/B4_anexar_commit.py --entrada ORIGINAL.csv --salida evidencias/B4_resultados_brutos.csv --fecha-ejecucion AAAA-MM-DDThh:mm:ss"""
import argparse, csv, subprocess
def commit():
    try: return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL).strip()
    except Exception: return "⟦COMPLETAR: commit (git rev-parse HEAD)⟧"
ap = argparse.ArgumentParser()
ap.add_argument("--entrada", required=True); ap.add_argument("--salida", required=True); ap.add_argument("--fecha-ejecucion", required=True)
a = ap.parse_args()
with open(a.entrada, newline="", encoding="utf-8") as f: filas = list(csv.reader(f))
h = commit()
with open(a.salida, "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows([filas[0] + ["fecha_ejecucion", "commit"]] + [r + [a.fecha_ejecucion, h] for r in filas[1:]])
print("escrito", a.salida, "| commit:", h)
