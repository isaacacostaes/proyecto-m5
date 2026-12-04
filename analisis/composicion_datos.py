"""Composición de las entradas: cuánto aporta cada clase de vehículo y cada cruce.

Lee los perfiles horarios ya calculados por analizar_congestion.py:
  - analisis/resultados/perfil_horario_vehiculo.csv  (6 clases × 24 horas × 2 tipos de día)
  - analisis/resultados/perfil_horario_cruce.csv     (12 cruces × 24 horas × 2 tipos de día)

Para cada clase y cada cruce calcula:
  - entradas promedio por día entre semana y en fin de semana (suma de las 24 horas);
  - entradas promedio por día en los 684 días, ponderando por número de días de cada tipo;
  - participación (%) en el total de entradas a la zona.

Uso, desde la raíz del repositorio:
    python analisis/composicion_datos.py
Genera analisis/resultados/composicion_clases_cruces.csv.
"""
import csv
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / 'analisis' / 'resultados'
TIPOS = ('Lunes a viernes', 'Fin de semana')


def promedios_diarios(nombre_archivo, columna_nombre, columna_region=None):
    """Suma las 24 horas de cada grupo y pondera los tipos de día por su número de días."""
    sumas = defaultdict(lambda: defaultdict(float))
    horas = defaultdict(lambda: defaultdict(set))
    dias = {}
    region = {}
    with (RESULTADOS / nombre_archivo).open(encoding='utf-8-sig', newline='') as f:
        for fila in csv.DictReader(f):
            nombre, tipo = fila[columna_nombre], fila['tipo_dia']
            sumas[nombre][tipo] += float(fila['promedio_entradas'])
            horas[nombre][tipo].add(int(fila['hour_of_day']))
            dias.setdefault(tipo, int(fila['dias_observados']))
            assert dias[tipo] == int(fila['dias_observados']), 'número de días inconsistente'
            if columna_region:
                region[nombre] = fila[columna_region]
    total_dias = sum(dias[t] for t in TIPOS)
    resultado = []
    for nombre, por_tipo in sumas.items():
        for tipo in TIPOS:
            assert horas[nombre][tipo] == set(range(24)), f'faltan horas en {nombre}, {tipo}'
        todos = sum(por_tipo[t] * dias[t] for t in TIPOS) / total_dias
        resultado.append({'nombre': nombre, 'region': region.get(nombre, ''),
                          'lunes_a_viernes': por_tipo[TIPOS[0]], 'fin_de_semana': por_tipo[TIPOS[1]],
                          'todos_los_dias': todos})
    return resultado, dias


def main():
    clases, dias_clases = promedios_diarios('perfil_horario_vehiculo.csv', 'vehiculo')
    cruces, dias_cruces = promedios_diarios('perfil_horario_cruce.csv', 'detection_group', 'detection_region')
    assert dias_clases == dias_cruces
    assert len(clases) == 6 and len(cruces) == 12

    # Las dos agrupaciones describen el mismo total de entradas a la zona.
    total_clases = sum(c['todos_los_dias'] for c in clases)
    total_cruces = sum(c['todos_los_dias'] for c in cruces)
    assert abs(total_clases - total_cruces) < 1e-6 * total_clases, 'los totales por clase y por cruce no coinciden'

    filas = []
    for grupo, elementos in (('Clase de vehículo', clases), ('Cruce', cruces)):
        for e in sorted(elementos, key=lambda e: -e['todos_los_dias']):
            filas.append({'agrupacion': grupo, 'nombre': e['nombre'], 'region': e['region'],
                          'entradas_dia_lunes_a_viernes': f"{e['lunes_a_viernes']:.2f}",
                          'entradas_dia_fin_de_semana': f"{e['fin_de_semana']:.2f}",
                          'entradas_dia_todos': f"{e['todos_los_dias']:.2f}",
                          'participacion_pct': f"{100 * e['todos_los_dias'] / total_clases:.2f}"})

    salida = RESULTADOS / 'composicion_clases_cruces.csv'
    with salida.open('w', encoding='utf-8', newline='') as f:
        escritor = csv.DictWriter(f, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)
    print(f'Total promedio: {total_clases:,.0f} entradas por día en {sum(dias_clases.values())} días.')
    for fila in filas:
        print(f"{fila['agrupacion']:<18} {fila['nombre']:<30} {float(fila['entradas_dia_todos']):>10,.0f}  {fila['participacion_pct']:>6}%")
    print(f'Tabla guardada en {salida.relative_to(RAIZ)}')


if __name__ == '__main__':
    main()
