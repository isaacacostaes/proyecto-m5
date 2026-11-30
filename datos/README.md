# Datos: cargo por congestión de Nueva York

Archivos:
- `mta_entradas_por_hora.csv`: una fila por fecha, hora, cruce y tipo de vehículo (1,185,264 filas).
- `cruces.csv`: nombre y región de cada `cruce_id` (12 puntos de entrada).
- `clases_vehiculo.csv`: nombre de cada `clase_id` (6 clases).

Fuente: Metropolitan Transportation Authority, "MTA Congestion Relief Zone Vehicle Entries: Beginning 2025", data.ny.gov, conjunto t6yz-b64h. Descargado el 28 de noviembre de 2026 y agregado de bloques de 10 minutos a horas.

Cobertura: del 5 de enero de 2025 (primer día del cobro) al 21 de noviembre de 2026. No hay datos anteriores al cobro.

Variables:
- `toll_date`, `hour_of_day`. El día de la semana se calcula a partir de la fecha.
- `time_period`: Peak u Overnight, la franja de tarifa.
- `clase_id`: tipo de vehículo (autos, camiones de una unidad, camiones articulados, autobuses, motocicletas, taxis y vehículos de alquiler). Se une con `clases_vehiculo.csv`.
- `cruce_id`: punto de entrada. Se une con `cruces.csv`.
- `crz_entries`: entradas a la zona de cobro.
- `excluded_roadway_entries`: entradas que se quedan en vías excluidas del cobro.

Los dos días del cambio al horario de verano tienen una hora menos. La MTA advierte que estos conteos no sirven para calcular recaudación.
