# B4 · Diseño experimental (fijado antes de ejecutar B5)

> Las métricas globales de Ultralytics ya se conocían; las métricas por instancia con IC de B5 no. Los umbrales se fijaron sin verlas.

**Pregunta:** ¿localiza un detector YOLOv8n ajustado con «Detección de Placas Peruanas» v2 las placas de carro y moto con exhaustividad suficiente para la primera etapa de la lectura de placas, y difiere el desempeño entre clases?
- **OE1.** Caracterizar y depurar el dataset registrando cada decisión.
- **OE2.** Estimar exhaustividad y precisión en prueba con IC 95 % frente al umbral 0.85.
- **OE3.** Comparar clases con tamaño del efecto y evaluar si la conclusión cambia con otras decisiones de depuración.

## Hipótesis
- **HP1:** exhaustividad por instancia ≥ 0.85. La tesis exige lectura completa ≥ 85 %; con más de 15 % de placas omitidas sería inalcanzable. Se acepta si el límite inferior unilateral 95 % (Clopper-Pearson) ≥ 0.85.
- **HP2:** sin diferencia de exhaustividad entre placa_carro y placa_moto (Fisher; h de Cohen).

## Variables y condiciones
Independiente: clase. Dependientes: exhaustividad y precisión por instancia (conf ≥ 0.25, IoU ≥ 0.5). Controladas: semilla 42, best.pt (época 63), 640 px, NMS-IoU 0.6, misma prueba.
Condiciones: carro vs moto; S0 base; S1 sin archivos mixtos; S2 IoU 0.75; S3 sin casi duplicados de train; S4 sin clase; S5 sin cajas diminutas.

## Repeticiones
Un entrenamiento (semilla 42; 0.96 h en T4): limitación declarada; el siguiente paso es 3 semillas. Evaluación determinista. Bootstrap de 10 000 remuestreos por imagen. 🟨 ⟦COMPLETAR: si ejecutas más semillas, anótalo⟧

## Amenazas a la validez
| Tipo | Amenaza | Control o declaración |
|---|---|---|
| Interna | Fotogramas casi idénticos entre particiones (12 pares) | Marcados; S3 los excluye |
| Interna | Etiquetas mixtas: Ultralytics descartó 28.2 % de valid y 26.9 % de test | Conversión a cajas; S1 reproduce su criterio |
| Interna | Un solo entrenamiento | Declarado |
| Externa | Cámara en movimiento; el sistema previsto usa cámaras fijas | No se generaliza |
| Externa | Solo escenas de Puno | Declarado |
| Constructo | Un solo punto de operación (conf 0.25) | Se reporta mAP y S2 |
| Constructo | Alcance de placa_moto (¿mototaxis?) | 🟨 ⟦COMPLETAR: confírmalo con el autor⟧ |
| Conclusión | Muestra pequeña y correlacionada | IC exactos y bootstrap; se declara optimismo |
| Conclusión | Seis escenarios (comparaciones múltiples) | Solo para ver estabilidad |
