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
