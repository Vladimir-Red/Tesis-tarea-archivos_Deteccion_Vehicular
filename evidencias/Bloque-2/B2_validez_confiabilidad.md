# B2 · Ficha de control experimental (artefacto)

**Qué mide:** el detector YOLOv8n localiza placas de carro y de moto; se evalúa con exhaustividad y precisión por instancia (conf ≥ 0.25, IoU ≥ 0.5) y, como contexto, mAP de Ultralytics.

## Qué controla el protocolo
| Variación | Control | Evidencia |
|---|---|---|
| Integridad del dato | SHA-256 del zip y de 4 379 archivos; el crudo no se edita | B3_hashes_crudos.txt |
| Aleatoriedad | Semilla 42 y modo determinista; bootstrap con semilla 42 | cuaderno 02; B5_preparar_analizar.py |
| Selección de modelo | Mejor modelo por validación (época 63); prueba usada una vez | registro del cuaderno 02 |
| Entorno | Ultralytics 8.4.250, PyTorch 2.14.1+cu130, Python 3.13, GPU Tesla T4 | requirements.txt |
| Depuración | Reglas fijadas antes, registradas; se marca, no se borra | B5_bitacora.csv |
| Punto de operación | conf 0.25, NMS-IoU 0.6, IoU 0.5 fijados en el script | constantes de B5 |

## Evidencia de validez reunida
1. **Etiquetas:** 3 314 filas en forma de polígono; Ultralytics descartó 174/1 914 (train), 51/181 (valid) y 25/93 (test).
2. **Consistencia entre dos cálculos:** mAP@0.5 de prueba 0.873 (Ultralytics) frente a 0.409 (cálculo propio del cuaderno 03). La comprobación **falló**: el cálculo propio ignoraba polígonos; ese intervalo no se reporta.
3. **Fuga:** 12 pares casi idénticos entre particiones; los nombres sugieren fotogramas de video repartidos al azar.

## Confiabilidad y pendientes
- Una sola ejecución (semilla 42): no se estimó variabilidad. 🟨 ⟦COMPLETAR: si repites con 3 semillas, anota resultados⟧
- Acuerdo entre anotadores no disponible. 🟨 ⟦COMPLETAR: quién etiquetó y con qué manual; si no se sabe, escribe 'no documentado'⟧
- Corregir etiquetas y reentrenar (cuadernos *_v2). 🟨 ⟦COMPLETAR: anota si ya los reejecutaste y la fecha⟧
