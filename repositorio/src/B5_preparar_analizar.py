#!/usr/bin/env python3
"""Bloque 5. 1) Lee el zip crudo (formato YOLO) sin modificarlo. 2) Tabla tidy (una fila por placa) marcando
anomalias sin borrar. 3) Predicciones en prueba (--pesos) o CSV (--predicciones: imagen,conf,cls,x1,y1,x2,y2 en px).
4) Exhaustividad/precision con IC, prueba de HP1, comparacion de clases y sensibilidad.
HP1: exhaustividad en prueba >= 0.85 (limite inferior unilateral 95 %). HP2: carro = moto (Fisher, h de Cohen).
Uso: python src/B5_preparar_analizar.py --zip "datos/crudos/Deteccion de Placas Peruanas.v2i.yolov8.zip" \\
        --pesos modelos/best.pt --salida datos/procesados --evidencias evidencias"""
import argparse, datetime, math, shutil, sys, zipfile
from pathlib import Path
import numpy as np, pandas as pd
from PIL import Image
from scipy import stats

# Reglas fijadas a priori (ver B4_diseno_experimental.md)
SEMILLA, CONF, NMS_IOU, MATCH_IOU, UMBRAL = 42, 0.25, 0.6, 0.5, 0.85
AREA_MIN_REL, HAMMING_MAX, B_BOOT = 0.0002, 5, 10000
BIT = []
def log(paso, regla, n, why):
    BIT.append(dict(orden=len(BIT) + 1, fecha_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                    paso=paso, regla=regla, n_afectados=n, justificacion=why))

def cp(k, n, nivel=0.95):
    if n == 0: return (np.nan, np.nan)
    a = 1 - nivel
    return (0.0 if k == 0 else float(stats.beta.ppf(a / 2, k, n - k + 1)), 1.0 if k == n else float(stats.beta.ppf(1 - a / 2, k + 1, n - k)))

def h_cohen(p1, p2): return 2 * math.asin(math.sqrt(p1)) - 2 * math.asin(math.sqrt(p2))

def boot(df, col):
    if not len(df): return (np.nan, np.nan)
    g = df.groupby("imagen")[col].agg(["sum", "count"]); s, c = g["sum"].to_numpy(), g["count"].to_numpy()
    i = np.random.default_rng(SEMILLA).integers(0, len(g), (B_BOOT, len(g)))
    e = s[i].sum(1) / c[i].sum(1)
    return (float(np.percentile(e, 2.5)), float(np.percentile(e, 97.5)))

def ahash(im):
    a = np.asarray(im.convert("L").resize((8, 8)), float)
    return int("".join("1" if b else "0" for b in (a > a.mean()).flatten()), 2)

def fmt(r): return "caja" if len(r) == 5 else "poligono" if (len(r) >= 7 and len(r) % 2 == 1) else "otra"

def preparar(zp, tmp):
    tmp = Path(tmp); shutil.rmtree(tmp, ignore_errors=True)
    with zipfile.ZipFile(zp) as z: z.extractall(tmp)
    y = next(tmp.rglob("data.yaml"), None); raiz = y.parent if y else tmp
    nombres = {0: "placa_carro", 1: "placa_moto"}
    if y:
        import yaml
        nm = yaml.safe_load(y.read_text(encoding="utf-8"))["names"]
        nombres = dict(enumerate(nm)) if isinstance(nm, list) else {int(k): v for k, v in nm.items()}
    log("lectura", "se extrae el zip crudo a una carpeta temporal", len(list(raiz.rglob("*"))), "el crudo no se edita")
    filas, hs = [], {}
    for s in ("train", "valid", "test"):
        for p in sorted((raiz / s / "images").glob("*")):
            if p.suffix.lower() not in {".jpg", ".jpeg", ".png"}: continue
            with Image.open(p) as im: W, H = im.size; hs[(s, p.name)] = ahash(im)
            lab = raiz / s / "labels" / (p.stem + ".txt")
            rows = [l.split() for l in lab.read_text().splitlines() if l.strip()] if lab.exists() else []
            base = dict(particion=s, imagen=p.name, ancho_px=W, alto_px=H)
            rows = [r for r in rows if fmt(r) != "otra"]
            if not rows:
                filas.append(dict(base, clase_id=np.nan, clase=None, formato_fila=None, cx=np.nan, cy=np.nan, w=np.nan, h=np.nan, area_rel=np.nan,
                                  f_poligono_convertido=0, f_archivo_mixto=0, f_fuera_de_rango=0, f_caja_diminuta=0, f_imagen_sin_etiquetas=1))
                continue
            mixto = int({fmt(r) for r in rows} >= {"caja", "poligono"})
            for r in rows:
                v = [float(x) for x in r[1:]]; fuera = int(any(x < 0 or x > 1 for x in v))
                if fmt(r) == "caja": cx, cy, w, h = v
                else:
                    x1, x2 = max(min(v[0::2]), 0), min(max(v[0::2]), 1); y1, y2 = max(min(v[1::2]), 0), min(max(v[1::2]), 1)
                    cx, cy, w, h = (x1 + x2) / 2, (y1 + y2) / 2, x2 - x1, y2 - y1
                cid = int(float(r[0]))
                filas.append(dict(base, clase_id=cid, clase=nombres.get(cid, "desconocida"), formato_fila=fmt(r), cx=cx, cy=cy, w=w, h=h, area_rel=w * h,
                                  f_poligono_convertido=int(fmt(r) == "poligono"), f_archivo_mixto=mixto, f_fuera_de_rango=fuera,
                                  f_caja_diminuta=int(w * h < AREA_MIN_REL), f_imagen_sin_etiquetas=0))
    df = pd.DataFrame(filas)
    tr = [h for (s, _), h in hs.items() if s == "train"]
    cd = {k: (np.nan if k[0] == "train" else int(any(bin(h ^ t).count("1") <= HAMMING_MAX for t in tr))) for k, h in hs.items()}
    df["f_casi_duplicado_train"] = [cd[(s, n)] for s, n in zip(df.particion, df.imagen)]
    log("anomalia", "filas poligono convertidas a la caja que las envuelve (f_poligono_convertido)", int(df.f_poligono_convertido.sum()), "el dataset mezcla cajas y poligonos; se marca, no se borra")
    log("anomalia", "imagenes con archivo mixto caja/poligono (f_archivo_mixto)", int(df[df.f_archivo_mixto == 1].imagen.nunique()), "Ultralytics las descarta; S1 las excluye")
    log("anomalia", "coordenadas fuera de [0,1] (f_fuera_de_rango)", int(df.f_fuera_de_rango.sum()), "se recortan y se marcan")
    log("anomalia", f"cajas con area relativa < {AREA_MIN_REL} (f_caja_diminuta)", int(df.f_caja_diminuta.sum()), "regla fijada antes del analisis; S5 las excluye")
    log("anomalia", f"imagenes valid/test casi identicas a train (Hamming <= {HAMMING_MAX})", int(df[df.f_casi_duplicado_train == 1].imagen.nunique()), "posible fuga; S3 las excluye de prueba")
    log("anomalia", "imagenes sin etiquetas (f_imagen_sin_etiquetas)", int(df.f_imagen_sin_etiquetas.sum()), "se conservan")
    log("exclusion", "ninguna fila eliminada del procesado", 0, "las exclusiones solo ocurren dentro de los escenarios de sensibilidad")
    return df, raiz, nombres

def predecir(pesos, test, raiz):
    from ultralytics import YOLO
    m = YOLO(pesos); out = []
    for n in test.imagen.unique():
        r = m.predict(str(raiz / "test" / "images" / n), conf=CONF, iou=NMS_IOU, imgsz=640, verbose=False)[0]
        for b, c, k in zip(r.boxes.xyxy.cpu().numpy(), r.boxes.conf.cpu().numpy(), r.boxes.cls.cpu().numpy()):
            out.append(dict(imagen=n, conf=float(c), cls=int(k), x1=b[0], y1=b[1], x2=b[2], y2=b[3]))
    return pd.DataFrame(out, columns=["imagen", "conf", "cls", "x1", "y1", "x2", "y2"])

def iou(a, b):
    i = max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u > 0 else 0.0

def emparejar(gt, pred, umbral=MATCH_IOU, sin_clase=False):
    gt = gt.reset_index(drop=True).copy(); gt["detectada"] = 0
    pred = pred[pred.conf >= CONF].sort_values("conf", ascending=False).reset_index(drop=True).copy(); pred["tp"] = 0
    for img, gi in gt.groupby("imagen"):
        libres = set(gi.index)
        for j, p in pred[pred.imagen == img].iterrows():
            mejor, mi = 0.0, None
            for i in libres:
                g = gt.loc[i]
                if not sin_clase and int(g.clase_id) != int(p.cls): continue
                v = iou((g.gx1, g.gy1, g.gx2, g.gy2), (p.x1, p.y1, p.x2, p.y2))
                if v > mejor: mejor, mi = v, i
            if mi is not None and mejor >= umbral:
                libres.discard(mi); gt.loc[mi, "detectada"] = 1; pred.loc[j, "tp"] = 1
    return gt, pred

def estimar(gt, pred, esc, nombres):
    out = []
    def fila(metrica, grupo, d, col):
        n, k = len(d), int(d[col].sum()); p = k / n if n else np.nan; lo, hi = cp(k, n); li = cp(k, n, 0.90)[0]
        r = dict(escenario=esc, metrica=metrica, grupo=grupo, n=n, k=k, estimacion=p, ic95_inf=lo, ic95_sup=hi, lim_inf_unilateral95=li)
        r["boot_imagen_ic95_inf"], r["boot_imagen_ic95_sup"] = boot(d, col)
        if metrica == "exhaustividad":
            r["decision_HP1"] = "sin datos" if not n else ("se acepta" if li >= UMBRAL else "no se acepta")
            if n:
                r["p_binomial_vs_085"] = float(stats.binomtest(k, n, UMBRAL, alternative="greater").pvalue)
                h = h_cohen(p, UMBRAL); r.update(h_cohen_vs_085=h, h_ic95_inf=h - 1.96 / math.sqrt(n), h_ic95_sup=h + 1.96 / math.sqrt(n))
        out.append(r)
    fila("exhaustividad", "todas", gt, "detectada")
    for i, nom in nombres.items(): fila("exhaustividad", nom, gt[gt.clase_id == i], "detectada")
    fila("precision", "todas", pred, "tp")
    for i, nom in nombres.items(): fila("precision", nom, pred[pred.cls == i], "tp")
    return pd.DataFrame(out)

def comparar(gt, nombres):
    i, j = list(nombres)[:2]; a, b = gt[gt.clase_id == i], gt[gt.clase_id == j]
    n1, n2, k1, k2 = len(a), len(b), int(a.detectada.sum()), int(b.detectada.sum())
    if not (n1 and n2): return pd.DataFrame()
    p1, p2 = k1 / n1, k2 / n2; h = h_cohen(p1, p2); se = math.sqrt(1 / n1 + 1 / n2)
    return pd.DataFrame([dict(comparacion=f"{nombres[i]} vs {nombres[j]}", n1=n1, k1=k1, p1=p1, n2=n2, k2=k2, p2=p2, diferencia=p1 - p2,
                              p_fisher=float(stats.fisher_exact([[k1, n1 - k1], [k2, n2 - k2]])[1]), h_cohen=h, h_ic95_inf=h - 1.96 * se, h_ic95_sup=h + 1.96 * se,
                              referencia_h="|h|<0.2 trivial; 0.2-0.5 pequeno; 0.5-0.8 mediano; >=0.8 grande")])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", required=True); ap.add_argument("--salida", default="datos/procesados"); ap.add_argument("--evidencias", default="evidencias")
    ap.add_argument("--pesos"); ap.add_argument("--predicciones")
    a = ap.parse_args()
    if not (a.pesos or a.predicciones): sys.exit("Indica --pesos (modelo) o --predicciones (CSV).")
    sal = Path(a.salida); sal.mkdir(parents=True, exist_ok=True)
    df, raiz, nombres = preparar(a.zip, sal / "_extraido")
    df.to_csv(sal / "B5_datos_procesados.csv", index=False)
    test = df[df.particion == "test"]
    g0 = test[test.f_imagen_sin_etiquetas == 0].copy()
    g0["gx1"] = (g0.cx - g0.w / 2) * g0.ancho_px; g0["gx2"] = (g0.cx + g0.w / 2) * g0.ancho_px
    g0["gy1"] = (g0.cy - g0.h / 2) * g0.alto_px;  g0["gy2"] = (g0.cy + g0.h / 2) * g0.alto_px
    pred = pd.read_csv(a.predicciones) if a.predicciones else predecir(a.pesos, test, raiz)
    pred.to_csv(sal / "B5_predicciones_test.csv", index=False)
    log("analisis", f"predicciones en {test.imagen.nunique()} imagenes de prueba (conf>={CONF}, NMS IoU={NMS_IOU})", len(pred), "punto de operacion fijado antes de calcular")
    esc = [("S0", "Base: toda la prueba, poligonos convertidos, IoU 0.5, por clase", {}),
           ("S1", "Excluir imagenes con archivo mixto (criterio Ultralytics)", dict(mixto=1)),
           ("S2", "IoU 0.75", dict(iou=0.75)),
           ("S3", "Excluir casi duplicadas de train", dict(dup=1)),
           ("S4", "Ignorar la clase al emparejar", dict(sin=True)),
           ("S5", "Excluir cajas diminutas", dict(dim=1))]
    todos, sens, base, cmp_ = [], [], None, pd.DataFrame()
    for cod, desc, q in esc:
        g = g0; excl = set()
        if q.get("mixto"): excl |= set(g[g.f_archivo_mixto == 1].imagen)
        if q.get("dup"): excl |= set(g[g.f_casi_duplicado_train == 1].imagen)
        g = g[~g.imagen.isin(excl)]
        if q.get("dim"): g = g[g.f_caja_diminuta == 0]
        p = pred[~pred.imagen.isin(excl)]
        g2, p2 = emparejar(g, p, q.get("iou", MATCH_IOU), q.get("sin", False))
        e = estimar(g2, p2, cod, nombres); todos.append(e)
        r = e[(e.metrica == "exhaustividad") & (e.grupo == "todas")].iloc[0]
        if cod == "S0": base = r.decision_HP1; cmp_ = comparar(g2, nombres)
        sens.append(dict(escenario=cod, descripcion=desc, n_instancias=int(r.n), exhaustividad=r.estimacion, ic95_inf=r.ic95_inf, ic95_sup=r.ic95_sup,
                         lim_inf_unilateral95=r.lim_inf_unilateral95, decision_HP1=r.decision_HP1,
                         cambia_conclusion_vs_S0="" if cod == "S0" else ("no aplica" if r.decision_HP1 == "sin datos" else ("sí" if r.decision_HP1 != base else "no"))))
        log("sensibilidad", f"{cod}: {desc}", int(r.n), "decision alternativa definida antes de ver resultados")
    res = pd.concat(todos, ignore_index=True)
    res[res.escenario == "S0"].to_csv(sal / "B5_resultados.csv", index=False)
    res.to_csv(sal / "B5_resultados_todos_los_escenarios.csv", index=False)
    cmp_.to_csv(sal / "B5_comparacion_clases.csv", index=False)
    pd.DataFrame(sens).to_csv(sal / "B5_sensibilidad.csv", index=False)
    pd.DataFrame(BIT).to_csv(sal / "B5_bitacora.csv", index=False)
    shutil.rmtree(sal / "_extraido", ignore_errors=True)
    ev = Path(a.evidencias); ev.mkdir(parents=True, exist_ok=True)
    for f in ["B5_datos_procesados.csv", "B5_bitacora.csv", "B5_resultados.csv", "B5_sensibilidad.csv", "B5_comparacion_clases.csv"]:
        shutil.copy(sal / f, ev / f)
    print(res[res.escenario == "S0"][["metrica", "grupo", "n", "k", "estimacion", "ic95_inf", "ic95_sup", "lim_inf_unilateral95"]].to_string(index=False))
    print(pd.DataFrame(sens)[["escenario", "n_instancias", "exhaustividad", "decision_HP1", "cambia_conclusion_vs_S0"]].to_string(index=False))

if __name__ == "__main__":
    main()
