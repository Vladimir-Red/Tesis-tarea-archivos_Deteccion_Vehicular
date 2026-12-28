# B4 · Ejecución en entorno limpio

> 🟨 ⟦COMPLETAR: registro de una ejecución REAL en carpeta nueva; anota lo ocurrido, sin texto de ejemplo⟧

```bash
git clone <URL del repositorio> examen_limpio && cd examen_limpio
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
# zip crudo en datos/crudos/ y pesos en modelos/best.pt
bash run_all.sh
git rev-parse HEAD
```
URL del repositorio: https://github.com/Vladimir-Red/Tesis-tarea-archivos_Deteccion_Vehicular

| Paso | Resultado | Qué falló y cómo se resolvió |
|---|---|---|
| Clonado | 🟨 ⟦COMPLETAR: ok / error⟧ | 🟨 ⟦COMPLETAR: ⟧ |
| pip install | 🟨 ⟦COMPLETAR: ok / error⟧ | 🟨 ⟦COMPLETAR: ⟧ |
| B3 hashes (¿coinciden con cuaderno 01?) | 🟨 ⟦COMPLETAR: ok / error⟧ | 🟨 ⟦COMPLETAR: ⟧ |
| B5 preparación y análisis | 🟨 ⟦COMPLETAR: ok / error⟧ | 🟨 ⟦COMPLETAR: ⟧ |
| B6 figuras | 🟨 ⟦COMPLETAR: ok / error⟧ | 🟨 ⟦COMPLETAR: ⟧ |

SO 🟨 ⟦COMPLETAR: SO⟧, Python 🟨 ⟦COMPLETAR: versión⟧, GPU 🟨 ⟦COMPLETAR: sí/no⟧, semilla 42.
**Fecha:** 🟨 ⟦COMPLETAR: AAAA-MM-DD hh:mm⟧ · **Commit:** 🟨 ⟦COMPLETAR: git rev-parse HEAD⟧

## Ejecución previa de referencia (no es la ejecución limpia)
- Preparación: 2026-12-20T19:36:10; entrenamiento guardado: 2026-12-20T20:30:26 UTC; evaluación: 2026-12-20T20:54:50.
- Modelo `best.pt`, SHA-256 `f099617a49fd1f34f9b7944ae1f9097e2822a0e382d56c3ecfaada39cc9ebd79`. Configuración e historial: `B4_configuracion_entrenamiento.json` y `B4_historial_entrenamiento.csv`.

## Incidencias conocidas (cuadernos 01–03 en Colab)
- Ultralytics ignoró imágenes con etiquetas mixtas (174, 51 y 25). Resolución: conversión de polígonos en cuadernos *_v2 y en B5.
- Bootstrap del cuaderno 03 incoherente (0.409 frente a 0.873). Resolución: B5 calcula por instancia sobre dato normalizado.
