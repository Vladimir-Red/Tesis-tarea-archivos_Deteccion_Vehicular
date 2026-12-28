#!/usr/bin/env bash
set -e
ZIP="datos/crudos/Deteccion de Placas Peruanas.v2i.yolov8.zip"
python src/B3_hashes.py --crudos datos/crudos --salida evidencias/B3_hashes_crudos.txt
python src/B5_preparar_analizar.py --zip "$ZIP" --pesos modelos/best.pt --salida datos/procesados --evidencias evidencias
python src/B6_generar_figuras.py --procesados datos/procesados --evidencias evidencias --crudo "$ZIP"
echo "Listo: revisa evidencias/"
