# Especificación del proyecto

**Nombre:** Isaac Lucio Acosta Estrada (integrante único). **Fecha:** 30/11/2026.
**Estado:** borrador elaborado con Codex a petición del estudiante; sujeto a revisión.

## 1. Pregunta
¿Cómo cambian las entradas horarias a la zona de cobro de Nueva York al iniciar y terminar Peak, por vehículo, cruce y tipo de día?

## 2. Modelo del Módulo 1
Conductores y transportistas eligen viajar, horario, ruta o transporte alternativo según beneficio menos tiempo, combustible y peaje; la autoridad busca reducir el costo social. El equilibrio privado iguala beneficio marginal y costo privado, ignorando demoras impuestas a terceros y generando exceso de viajes. Un impuesto pigouviano igual al daño marginal externo en el óptimo internaliza ese costo; el peaje observado no necesariamente es óptimo.

## 3. Predicción
Si domina el incentivo del precio, autos mostrará variación negativa al iniciar Peak y positiva al terminarlo, en ambos tipos de día. Un signo contrario contradice esa predicción descriptiva simple, sin refutar el modelo manteniendo lo demás constante. Taxis/FHV se describen aparte: su cargo por viaje no cambia entre franjas; no constituyen un control causal.

## 4. Datos y variables
Tres CSV de `datos/`, 05/01/2025–21/11/2026. Resultado: `crz_entries`; vías excluidas, separadas. Catálogos unidos por `clase_id` y `cruce_id`. Hora local: `hour_of_day`; tipo de día según `toll_date`: lunes-viernes, incluidos festivos, frente a sábado-domingo. Peak: [05:00,21:00) entre semana y [09:00,21:00) fines de semana, validado contra `time_period`. Muestra principal: días de 24 horas con 72 combinaciones cruce-clase por hora; sin imputación.

## 5. Análisis
Validar claves, faltantes, conteos, catálogos y franjas. Sumar entradas por fecha-hora y grupo; promediar fechas con igual peso. En cada cambio b, emparejar [b−1,b) y [b,b+1) del mismo día. Métrica: 100 × (media posterior/media anterior − 1); denominador cero: indefinida. Reportar niveles, diferencia y pares por vehículo, cruce y ambos. Sensibilidad: dos horas, separación por año e inclusión de días de 23 horas con ventanas observadas. Éxito técnico: reproducir todo con un comando. Contraste: signos de autos en las cuatro comparaciones; sin inferencia causal.

## 6. Figura objetivo
Paneles por vehículo: X, hora local (0–23); Y, entradas promedio por hora a toda la zona; líneas por tipo de día y marcas de Peak. Mapas de variación porcentual por vehículo y cruce, centrados en cero.

## 7. Limitaciones
Sin periodo previo, contrafactual ni pagos individuales no se identifica causalidad, elasticidad o recaudación. Rutinas, clima, estacionalidad, festivos, créditos y exenciones pueden explicar los patrones. Entradas no equivalen a vehículos únicos; agregar horas oculta ajustes de minutos. No se mide velocidad, contaminación o bienestar.

## Revisión cruzada
**Revisó:** pendiente. **Ambigüedad, predicción cuestionada y sugerencia:** pendientes de revisión real por un compañero.

## Ampliación autorizada: temporalidad mensual (4 de diciembre de 2026)

El estudiante solicitó observar si las entradas disminuyeron entre el inicio y el final de los datos y eligió el promedio diario por mes. Esta ampliación complementa la pregunta horaria original.

- Variable: `crz_entries`, sumada por fecha en los doce cruces, por clase y para el total. Vías excluidas fuera del cálculo.
- Muestra: la misma principal de días completos (24 horas, 72 combinaciones cruce-clase por hora); no se imputan los dos días de 23 horas.
- Métrica: suma de entradas de las fechas incluidas del mes dividida entre su número de fechas. Cada fecha pesa lo mismo. Se reportan días observados e incluidos.
- Figura: mes en el eje X y entradas promedio por día en Y; una figura del total y seis paneles por clase con escalas propias desde cero.
- Meses parciales: enero de 2025 y noviembre de 2026 se conservan, señalados como cobertura parcial. No se comparan totales mensuales de distinta duración.
- Comparación: `100 × (media final / media inicial − 1)`, tanto en los extremos disponibles como entre el primer y último mes calendario completos. No es el promedio de porcentajes diarios.
- Alcance: descripción temporal; estacionalidad y composición de días pueden explicar diferencias. No identifica una tendencia monotónica, el efecto causal del peaje ni cambios en congestión.
- Reproducción: `python analisis/temporalidad_mensual.py`, también incluido en `python analisis/reproducir_perfiles.py`.


## Integración autorizada del paquete temporal actualizado

Se incorpora la comparación del 5 de enero al 21 de noviembre de 2025 frente a la misma ventana de 2026. Cada año tiene 320 días completos. Se suman entradas por fecha y grupo y se promedian fechas con igual peso; cambio = `100 × (media 2026 / media 2025 − 1)`. La tabla desglosa total, mes, clase, cruce, tipo de día y franja. En franjas se suman entradas diarias de cada franja; no son promedios por hora. Se valida la misma cobertura completa de 24 horas y 72 combinaciones cruce-clase por hora.

La figura de variación mensual compara la media de cada mes con la media diaria de su clase en todo el periodo, ponderada por fechas: `100 × (media del mes / media del periodo − 1)`. Incluye 684 días completos y 23 meses; señala los extremos parciales. Su escala de color satura en ±30%, con valores numéricos explícitos. No estima estacionalidad aislada ni efecto causal. Ambos cálculos se reproducen con el comando completo y complementan las comparaciones horarias y de extremos.
