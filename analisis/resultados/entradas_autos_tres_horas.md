# Entradas de autos por bloques de tres horas

Autos, pickups y vans; suma de los 12 cruces, usando crz_entries. Se excluyen las entradas a vias excluidas.

Cobertura: 5 de enero de 2025 a 21 de noviembre de 2026. Muestra de dias completos: 684 (490 de lunes a viernes y 194 de fin de semana). Lunes a viernes incluye festivos. Horas locales de Nueva York.

Cada porcentaje compara las entradas promedio por bloque con las del bloque inmediatamente anterior del mismo tipo de dia: 100 x (promedio del bloque actual / promedio del bloque anterior - 1). Cada fecha tiene igual peso. El bloque inicial no se compara con el dia anterior. Los intervalos incluyen la hora inicial y excluyen la final.

| Horario | Entradas promedio: lunes a viernes | Cambio | Entradas promedio: fin de semana | Cambio |
|---|---:|---:|---:|---:|
| 00:00-03:00 | 7,592.40 | Base inicial | 12,593.10 | Base inicial |
| 03:00-06:00 | 16,312.39 | +114.85% | 10,057.99 | -20.13% |
| 06:00-09:00 | 53,729.91 | +229.38% | 30,973.72 | +207.95% |
| 09:00-12:00 | 47,874.31 | -10.90% | 42,623.20 | +37.61% |
| 12:00-15:00 | 42,981.74 | -10.22% | 49,117.01 | +15.24% |
| 15:00-18:00 | 44,274.34 | +3.01% | 48,138.30 | -1.99% |
| 18:00-21:00 | 35,544.38 | -19.72% | 40,865.56 | -15.11% |
| 21:00-24:00 | 25,717.35 | -27.65% | 31,139.90 | -23.80% |

Son variaciones descriptivas de entradas observadas, utilizadas como indicador del flujo de trafico. No son cambios del impuesto, elasticidades ni efectos causales del peaje. Los bloques de tres horas no coinciden necesariamente con los cambios de tarifa.

Fuente: datos/mta_entradas_por_hora.csv del repositorio; descripcion en datos/README.md.

Reproduccion desde la raiz, con Python 3.11 o posterior (biblioteca estandar):

```powershell
python analisis/tabla_tres_horas.py
```
