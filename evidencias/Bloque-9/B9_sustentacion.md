# B9 · Sustentación (5 minutos)

| Tiempo | Parte | Qué decir |
|---|---|---|
| 0:00–0:45 | Problema | Para vigilar estacionamientos restringidos en Puno hay que leer placas; antes hay que localizarlas, y no hay cifras con intervalos para esa etapa en escenas de Puno |
| 0:45–1:45 | Método | Dataset v2 (2 188 imágenes, hash); depuré marcando sin borrar; YOLOv8n semilla 42; evalué con conf 0.25 e IoU 0.5; Clopper-Pearson, HP1 ≥ 0.85, Fisher y h de Cohen |
| 1:45–3:15 | Resultado | Exhaustividad ⟦COMPLETAR: valor⟧ (IC ⟦COMPLETAR: inf–sup⟧); HP1 ⟦COMPLETAR: se acepta / no⟧; carro ⟦COMPLETAR: valor⟧ vs moto ⟦COMPLETAR: valor⟧. Mostrar B6_fig1 |
| 3:15–4:15 | Limitación | Casi duplicados y partición por fotogramas pueden inflar métricas; con S3 la conclusión ⟦COMPLETAR: cambió / no cambió⟧ |
| 4:15–5:00 | Siguiente paso | Dividir por video, 3 semillas, cámaras fijas, comparar lectura de caracteres |

## Preguntas difíciles
**1. «Ultralytics descartó cerca del 27 % de la prueba. ¿No invalida los resultados?»** La versión inicial sí cubría solo parte del dato (25 de 93 test, 51 de 181 valid). Convertí los polígonos, marqué las imágenes y comparé con todas (S0) y sin ellas (S1): ⟦COMPLETAR: resultado⟧. Además no reporté mi bootstrap de 0.409 porque no coincidía con 0.873.

**2. «¿Cómo sabe que no hubo fuga?»** No lo sé del todo: hay 12 pares casi idénticos y los nombres sugieren fotogramas de video repartidos al azar. Lo declaro y S3 los excluye; la solución es dividir por video.

**3. «¿Por qué 0.85 y qué pasa con cámaras fijas?»** La tesis exige lectura completa ≥ 85 %, que no puede superar la fracción de placas localizadas. Este examen evalúa solo la primera etapa y con cámara en movimiento; no generalizo a cámaras fijas.
