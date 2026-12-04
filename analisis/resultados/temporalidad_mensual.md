# Temporalidad: promedio diario por mes

Cobertura: 05/01/2025–21/11/2026. 684 días incluidos; 2 excluidos: 09/03/2025, 08/03/2026.

Se suma `crz_entries` por fecha en los doce cruces y se calcula la media de las fechas incluidas en cada mes. Se repite por cada una de las seis clases y para el total. No se usa `excluded_roadway_entries`. Se conserva la muestra principal de días con 24 horas y 72 combinaciones por hora. No se imputa ni se anualiza.

Enero de 2025 cubre desde el día 5 y noviembre de 2026 hasta el día 21. Los meses con cambio de horario pierden un día de 23 horas, aunque su cobertura calendario sea completa.

| Comparación | Vehículo | Inicial (entradas/día) | Final (entradas/día) | Cambio |
|---|---|---:|---:|---:|
| 2025-01 a 2026-11 | Total | 471,793.52 | 489,979.52 | +3.85% |
| 2025-01 a 2026-11 | Autos, pickups y vans | 267,720.85 | 257,965.95 | -3.64% |
| 2025-01 a 2026-11 | Camiones de una unidad | 19,791.89 | 18,593.95 | -6.05% |
| 2025-01 a 2026-11 | Camiones articulados | 1,359.22 | 869.52 | -36.03% |
| 2025-01 a 2026-11 | Autobuses | 8,538.33 | 8,831.52 | +3.43% |
| 2025-01 a 2026-11 | Motocicletas | 1,515.81 | 1,290.52 | -14.86% |
| 2025-01 a 2026-11 | Taxis y FHV | 172,867.41 | 202,428.05 | +17.10% |
| 2025-02 a 2026-10 | Total | 477,353.79 | 500,133.06 | +4.77% |
| 2025-02 a 2026-10 | Autos, pickups y vans | 266,795.46 | 268,010.61 | +0.46% |
| 2025-02 a 2026-10 | Camiones de una unidad | 19,313.04 | 18,879.45 | -2.25% |
| 2025-02 a 2026-10 | Camiones articulados | 1,214.39 | 888.13 | -26.87% |
| 2025-02 a 2026-10 | Autobuses | 8,232.46 | 9,148.87 | +11.13% |
| 2025-02 a 2026-10 | Motocicletas | 1,570.04 | 1,505.32 | -4.12% |
| 2025-02 a 2026-10 | Taxis y FHV | 180,228.39 | 201,700.68 | +11.91% |

Cambio (%) = 100 × (promedio final / promedio inicial − 1). No se promedian cambios diarios. Un cambio entre extremos no prueba una tendencia continua.

Los promedios mensuales pueden reflejar estacionalidad y distintas proporciones de días hábiles, fines de semana y festivos. No hay periodo previo al programa ni contrafactual. Esta comparación describe entradas y no mide congestión o el efecto causal del peaje.

Reproducir: `python analisis/temporalidad_mensual.py`. Figuras en `sitio/figuras/temporalidad_mensual_*.png` y `.svg`.
