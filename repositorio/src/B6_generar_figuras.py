#!/usr/bin/env python3
"""Bloque 6: B6_fig1.png (comparacion con IC 95 %), B6_fig2.png (distribucion) y B6_trazabilidad.csv, solo desde datos/procesados/.
Uso: python src/B6_generar_figuras.py --procesados datos/procesados --evidencias evidencias --crudo "datos/crudos/<zip>" """
import argparse, datetime, hashlib, shutil
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
UMBRAL, SCRIPT = 0.85, "src/B6_generar_figuras.py"
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def fig1(r, out):
    grupos = ["todas"] + [g for g in r.grupo.unique() if g != "todas"]; x = np.arange(len(grupos))
    fig, ax = plt.subplots(figsize=(8.2, 5.2), dpi=200)
    for m, lab, col, d in [("exhaustividad", "Exhaustividad", "#1f77b4", -0.17), ("precision", "Precisión", "#ff7f0e", 0.17)]:
        f = r[r.metrica == m].set_index("grupo").reindex(grupos); y = f.estimacion.to_numpy(float)
        ax.errorbar(x + d, y, yerr=np.vstack([y - f.ic95_inf, f.ic95_sup - y]), fmt="o", color=col, capsize=5, label=f"{lab} (IC 95 %)")
        for xi, yi, n in zip(x + d, y, f.n):
            if not np.isnan(yi): ax.annotate(f"n={int(n)}", (xi, yi), textcoords="offset points", xytext=(9, 6), fontsize=8, color=col)
    ax.axhline(UMBRAL, color="crimson", ls="--", label=f"Umbral de HP1 = {UMBRAL}")
    ax.set_xticks(x, grupos); ax.set_ylim(0, 1.08); ax.set_xlim(-0.6, len(grupos) - 0.3)
    ax.set_xlabel("Grupo de placas (clase)"); ax.set_ylabel("Proporción (0 a 1)")
    ax.set_title("Exhaustividad y precisión de YOLOv8n en prueba\n(confianza ≥ 0.25, IoU ≥ 0.5; IC 95 % de Clopper-Pearson)", fontsize=11)
    ax.grid(axis="y", alpha=.3); ax.legend(loc="lower left", fontsize=8)
    fig.text(0.01, 0.005, f"Fuente: datos/procesados/B5_resultados.csv (script {SCRIPT}).", fontsize=7)
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(out); plt.close(fig)
def fig2(df, out):
    d = df[(df.f_imagen_sin_etiquetas == 0) & (df.area_rel > 0)].copy(); d["g"] = d.particion + "\n" + d.clase.astype(str)
    orden = [o for o in (f"{s}\n{c}" for s in ("train", "valid", "test") for c in sorted(d.clase.dropna().unique())) if o in set(d.g)]
    datos = [100 * d.loc[d.g == o, "area_rel"].to_numpy() for o in orden]
    col = {"placa_carro": "#9ecae1", "placa_moto": "#fdd0a2"}
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=200)
    bp = ax.boxplot(datos, patch_artist=True, flierprops=dict(markersize=2, alpha=.4))
    ax.set_xticks(range(1, len(orden) + 1), orden)
    for p, o in zip(bp["boxes"], orden): p.set_facecolor(col.get(o.split("\n")[1], "#ddd"))
    for i, v in enumerate(datos, 1): ax.annotate(f"n={len(v)}", (i, v.max()), textcoords="offset points", xytext=(0, 5), ha="center", fontsize=7)
    ax.set_yscale("log"); ax.set_ylim(ax.get_ylim()[0], ax.get_ylim()[1] * 4)
    ax.set_ylabel("Área de la caja (% del área de la imagen, escala log)"); ax.set_xlabel("Partición y clase")
    ax.set_title("Distribución del tamaño de las placas etiquetadas por partición y clase", fontsize=11)
    ax.legend(handles=[Patch(facecolor=c, label=k) for k, c in col.items()], title="Clase", fontsize=8, loc="upper right"); ax.grid(axis="y", alpha=.3)
    fig.text(0.01, 0.005, f"Fuente: datos/procesados/B5_datos_procesados.csv (script {SCRIPT}). Una observación = una placa.", fontsize=7)
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(out); plt.close(fig)
ap = argparse.ArgumentParser()
ap.add_argument("--procesados", default="datos/procesados"); ap.add_argument("--evidencias", default="evidencias")
ap.add_argument("--crudo", default="datos/crudos/Deteccion de Placas Peruanas.v2i.yolov8.zip")
a = ap.parse_args(); pro = Path(a.procesados); ev = Path(a.evidencias); ev.mkdir(parents=True, exist_ok=True)
pd_, pr = pro / "B5_datos_procesados.csv", pro / "B5_resultados.csv"
fig1(pd.read_csv(pr), pro / "B6_fig1.png"); fig2(pd.read_csv(pd_), pro / "B6_fig2.png")
cr = Path(a.crudo); hc = sha(cr) if cr.exists() else "⟦COMPLETAR: SHA-256 del crudo⟧"
filas = []
for f, dato in [("B6_fig1.png", pr), ("B6_fig2.png", pd_)]:
    filas.append(dict(figura=f, sha256_figura=sha(pro / f), script=SCRIPT, dato_procesado=str(dato), sha256_procesado=sha(dato),
                      script_del_procesado="src/B5_preparar_analizar.py", dato_crudo=str(cr), sha256_crudo=hc,
                      generado_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")))
    shutil.copy(pro / f, ev / f)
pd.DataFrame(filas).to_csv(ev / "B6_trazabilidad.csv", index=False)
print("figuras y trazabilidad en", ev)
