# Detección de placas vehiculares (YOLOv8n) en escenas urbanas de Puno

**Autor:** ⟦COMPLETAR: nombre y código⟧ · **Curso:** SIS233, 2026-II

## Objetivo
Estimar si un detector YOLOv8n localiza placas de carro y moto con exhaustividad ≥ 0.85 y comparar clases, con incertidumbre cuantificada. Es la primera etapa de una tesis sobre estacionamiento en zonas restringidas.

## Estructura
`datos/crudos/` (zip intacto) · `datos/procesados/` · `src/` (B3–B6) · `notebooks/` (entrenamiento) · `modelos/best.pt` · `run_all.sh` · `requirements.txt`

## Ejecución en entorno limpio
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
bash run_all.sh
```

## Datos, licencia y ética
Dataset «Detección de Placas Peruanas» v2 (Roboflow Universe, CC BY 4.0; SHA-256 del zip `322055f600d8459666caeaf77b66b6f63a8d2a053b857e33f725ee7fd861d53f`). Contiene placas y personas: no publicar imágenes sin enmascarar. Código: MIT.

## Limitaciones
Etiquetas mixtas; casi duplicados entre particiones; un solo entrenamiento; cámara en movimiento.
