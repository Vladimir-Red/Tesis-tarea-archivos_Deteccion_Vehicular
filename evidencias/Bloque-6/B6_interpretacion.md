# B6 · Interpretación de las figuras

> 🟨 ⟦COMPLETAR: llena con B5_resultados.csv tras ejecutar B5 y B6⟧

## Figura 1 (B6_fig1.png): exhaustividad y precisión por clase, IC 95 %
- **Observado:** exhaustividad total ⟦COMPLETAR: valor⟧ (IC ⟦COMPLETAR: inf–sup⟧); placa_carro ⟦COMPLETAR: valor⟧; placa_moto ⟦COMPLETAR: valor⟧; precisión ⟦COMPLETAR: valor⟧.
- **Observado:** el límite inferior unilateral total fue ⟦COMPLETAR: valor⟧, ⟦COMPLETAR: por encima / por debajo⟧ de la línea de 0.85.
- **Inferido:** HP1 ⟦COMPLETAR: se acepta / no se acepta⟧; la diferencia entre clases ⟦COMPLETAR: es / no es⟧ distinguible (Fisher p = ⟦COMPLETAR: valor⟧, h = ⟦COMPLETAR: valor⟧).
- **Cautela:** placas de una misma imagen y fotogramas vecinos no son independientes; los intervalos probablemente son optimistas.

## Figura 2 (B6_fig2.png): tamaño de las placas por partición y clase
- **Observado:** mediana del área de placa_carro: train ⟦COMPLETAR: valor⟧ %, test ⟦COMPLETAR: valor⟧ %; placa_moto: ⟦COMPLETAR: valor⟧ % y ⟦COMPLETAR: valor⟧ %.
- **Observado:** la dispersión es ⟦COMPLETAR: similar / distinta⟧ entre particiones.
- **Inferido:** ⟦COMPLETAR: si es similar, el tamaño no explica diferencias de desempeño; si es distinta, es un confusor posible⟧.
- **No inferible:** no dice nada sobre calidad de etiquetas ni fuga de información.

Trazabilidad: B6_trazabilidad.csv (figura → script → procesado → crudo, con SHA-256).
