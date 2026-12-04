"""Cambio de las entradas a lo largo del tiempo: segundo año del cobro frente al primero.

Los datos empiezan el 5 de enero de 2025, el primer día del cobro, así que NO hay un
periodo previo para medir cuánto redujo el peaje el tránsito. Lo que sí se puede medir
es cómo cambiaron las entradas del primer al segundo año del programa, comparando las
mismas fechas del calendario: del 5 de enero al 21 de noviembre de 2025 y de 2026.

Métrica: entradas promedio por día (suma de todas las horas, cruces y clases de cada
fecha, promediada con igual peso por fecha). Solo días completos de 24 horas.
Cambio (%) = 100 × (promedio 2026 / promedio 2025 − 1).

Uso, desde la raíz del repositorio:
    python analisis/tendencia_temporal.py
Genera:
    analisis/resultados/tendencia_temporal.csv
    sitio/figuras/tendencia_temporal.svg y .png
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / 'datos'
RESULTADOS = RAIZ / 'analisis' / 'resultados'
FIGURAS = RAIZ / 'sitio' / 'figuras'

INICIO, FIN = '01-05', '11-21'   # misma ventana del calendario en ambos años
MESES = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov']
NOMBRES_CLASE = {1: 'Autos, pickups y vans', 2: 'Camiones de una unidad', 3: 'Camiones articulados',
                 4: 'Autobuses', 5: 'Motocicletas', 6: 'Taxis y FHV'}

TINTA = '#172d43'
GRIS = '#6b7785'
ANIO_1 = '#a3adb8'      # 2025: primer año, en gris
ANIO_2 = '#0039a6'      # 2026: segundo año, azul MTA
BAJA = '#2f7d45'        # menos entradas
SUBE = '#c2410c'        # más entradas


def cargar():
    datos = pd.read_csv(DATOS / 'mta_entradas_por_hora.csv', parse_dates=['toll_date'])
    assert not datos.duplicated(['toll_date', 'hour_of_day', 'clase_id', 'cruce_id']).any()
    filas = datos.groupby('toll_date').size()
    horas = datos.groupby('toll_date')['hour_of_day'].nunique()
    completos = horas[(horas == 24) & (filas == 1728)].index
    datos = datos[datos['toll_date'].isin(completos)].copy()
    dia_mes = datos['toll_date'].dt.strftime('%m-%d')
    datos = datos[(dia_mes >= INICIO) & (dia_mes <= FIN)].copy()
    datos['anio'] = datos['toll_date'].dt.year
    datos['mes'] = datos['toll_date'].dt.month
    datos['tipo_dia'] = datos['toll_date'].dt.dayofweek.map(lambda d: 'Fin de semana' if d >= 5 else 'Lunes a viernes')
    datos['franja'] = datos['time_period'].map({'Peak': 'Tarifa alta (Peak)', 'Overnight': 'Tarifa baja (noche)'})
    assert set(datos['anio']) == {2025, 2026}
    return datos


def promedio_diario(datos, grupos):
    """Entradas promedio por día para cada combinación de año y grupos."""
    por_fecha = datos.groupby(['anio'] + grupos + ['toll_date'])['crz_entries'].sum()
    tabla = por_fecha.groupby(['anio'] + grupos).mean().unstack('anio')
    dias = datos.groupby('anio')['toll_date'].nunique()
    tabla['cambio_pct'] = 100 * (tabla[2026] / tabla[2025] - 1)
    return tabla, dias


def construir_tabla(datos):
    filas = []
    total, dias = promedio_diario(datos.assign(todo='Total'), ['todo'])
    for dimension, columna in (('Total', 'todo'), ('Mes', 'mes'), ('Tipo de día', 'tipo_dia'),
                               ('Franja de tarifa', 'franja'), ('Clase de vehículo', 'clase_id'),
                               ('Cruce', 'cruce_id')):
        base = datos.assign(todo='Total')
        tabla, _ = promedio_diario(base, [columna])
        for clave, fila in tabla.iterrows():
            nombre = clave
            if columna == 'mes':
                nombre = MESES[clave - 1]
            elif columna == 'clase_id':
                nombre = NOMBRES_CLASE[clave]
            filas.append({'dimension': dimension, 'grupo': nombre,
                          'entradas_dia_2025': round(fila[2025], 1), 'entradas_dia_2026': round(fila[2026], 1),
                          'cambio_pct': round(fila['cambio_pct'], 2)})
    tabla = pd.DataFrame(filas)
    cruces = pd.read_csv(DATOS / 'cruces.csv').set_index('cruce_id')['detection_group']
    es_cruce = tabla['dimension'] == 'Cruce'
    tabla.loc[es_cruce, 'grupo'] = tabla.loc[es_cruce, 'grupo'].map(cruces)
    return tabla, dias


def barras(ax, tabla, titulo, colores_neutros=()):
    tabla = tabla.iloc[::-1]
    colores = ['#a3adb8' if g in colores_neutros else (BAJA if c < 0 else SUBE)
               for g, c in zip(tabla['grupo'], tabla['cambio_pct'])]
    ax.barh(tabla['grupo'], tabla['cambio_pct'], color=colores, height=0.62)
    ax.axvline(0, color='#7d8a97', lw=1)
    limite = max(abs(tabla['cambio_pct'])) * 1.35
    ax.set_xlim(-limite, limite * 0.55)
    for y, valor in enumerate(tabla['cambio_pct']):
        ax.text(valor + (-0.6 if valor < 0 else 0.6), y, f'{valor:+.1f}%', va='center',
                ha='right' if valor < 0 else 'left', fontsize=9.5, color=TINTA)
    ax.set_title(titulo, loc='left', fontsize=12, fontweight='bold', color=TINTA, pad=8)
    ax.tick_params(axis='y', length=0, labelsize=10, labelcolor=TINTA)
    ax.tick_params(axis='x', labelsize=9, colors=GRIS)
    ax.set_xlabel('Cambio 2026 vs. 2025 (%)', fontsize=9.5, color=GRIS)
    for borde in ('top', 'right', 'left'):
        ax.spines[borde].set_visible(False)
    ax.spines['bottom'].set_color('#c4ccd5')


def generar(tabla, dias):
    total = tabla[tabla['dimension'] == 'Total'].iloc[0]
    meses = tabla[tabla['dimension'] == 'Mes']
    clases = tabla[tabla['dimension'] == 'Clase de vehículo'].sort_values('entradas_dia_2025', ascending=False)
    otros = tabla[tabla['dimension'].isin(['Franja de tarifa', 'Tipo de día'])]
    menos_por_dia = total['entradas_dia_2025'] - total['entradas_dia_2026']

    with plt.rc_context({'font.family': ['Arial', 'DejaVu Sans'], 'svg.fonttype': 'none',
                         'svg.hashsalt': 'tendencia-temporal-v1'}):
        fig = plt.figure(figsize=(16, 9), facecolor='white')
        ax_mes = fig.add_axes([0.05, 0.14, 0.50, 0.62])
        ax_clase = fig.add_axes([0.73, 0.47, 0.25, 0.30])
        ax_otro = fig.add_axes([0.73, 0.14, 0.25, 0.21])

        # Panel A: promedio diario por mes
        x = range(len(meses))
        for anio, color, ancho in ((2025, ANIO_1, 2.4), (2026, ANIO_2, 2.8)):
            valores = meses[f'entradas_dia_{anio}'] / 1000
            ax_mes.plot(x, valores, color=color, lw=ancho, marker='o', ms=6, mec='white', mew=1.2, zorder=3)
            ax_mes.text(len(meses) - 0.85, valores.iloc[-1], str(anio), color=color, fontsize=12,
                        fontweight='bold', va='center')
        for i, (_, fila) in enumerate(meses.iterrows()):
            ax_mes.text(i, 404, f"{fila['cambio_pct']:+.1f}%", ha='center', fontsize=9.5,
                        color=BAJA if fila['cambio_pct'] < 0 else SUBE, fontweight='bold')
        ax_mes.text(-0.45, 413, 'Cambio de 2026 frente al mismo mes de 2025:', fontsize=9.5, color=GRIS)
        ax_mes.set_xticks(list(x))
        ax_mes.set_xticklabels(MESES, fontsize=10, color=TINTA)
        ax_mes.set_xlim(-0.5, len(meses) - 0.1)
        ax_mes.set_ylim(400, 530)
        ax_mes.set_ylabel('Miles de entradas por día', fontsize=10.5, color=TINTA)
        ax_mes.tick_params(axis='y', labelsize=9.5, colors=GRIS)
        ax_mes.grid(axis='y', color='#e5e9ee', lw=0.8)
        ax_mes.set_axisbelow(True)
        for borde in ('top', 'right'):
            ax_mes.spines[borde].set_visible(False)
        ax_mes.set_title('①  Entradas promedio por día, cada mes', loc='left', fontsize=13, fontweight='bold',
                         color=TINTA, pad=10)
        ax_mes.text(0, -0.13, 'El eje vertical empieza en 400 mil para que se vea la diferencia entre años.',
                    transform=ax_mes.transAxes, fontsize=9, color=GRIS)

        # Panel B y C: cambio por clase, franja y tipo de día
        barras(ax_clase, clases, '②  Por clase de vehículo', colores_neutros=('Taxis y FHV',))
        barras(ax_otro, otros, '③  Por franja de tarifa y tipo de día')

        fig.text(0.05, 0.935,
                 f"En el segundo año del cobro entraron {abs(total['cambio_pct']):.1f}% menos entradas que en el primero",
                 fontsize=20, fontweight='bold', color=TINTA)
        fig.text(0.05, 0.893,
                 f"Mismas fechas (5 ene–21 nov): {total['entradas_dia_2025']:,.0f} entradas por día en 2025 frente a "
                 f"{total['entradas_dia_2026']:,.0f} en 2026, unas {menos_por_dia:,.0f} menos. La caída se concentra en autos "
                 f"({clases.iloc[0]['cambio_pct']:+.1f}%); los taxis y FHV casi no cambian.",
                 fontsize=12, color=TINTA)
        fig.text(0.05, 0.858,
                 'No mide cuánto redujo el peaje el tránsito: los datos empiezan el primer día del cobro y no hay un periodo previo para comparar.',
                 fontsize=11, color=SUBE)
        fig.text(0.05, 0.03,
                 f"Fuente: MTA, entradas a la zona de cobro. {dias[2025]} días completos de 2025 y {dias[2026]} de 2026 "
                 '(5 ene–21 nov). Taxis y FHV en gris: su cargo es por viaje y no cambia entre franjas. '
                 'La tarifa fue la misma en ambos años.',
                 fontsize=9, color=GRIS)

        FIGURAS.mkdir(parents=True, exist_ok=True)
        fig.savefig(FIGURAS / 'tendencia_temporal.svg', facecolor='white', metadata={'Date': None})
        fig.savefig(FIGURAS / 'tendencia_temporal.png', dpi=150, facecolor='white')
        ruta_svg = FIGURAS / 'tendencia_temporal.svg'
        ruta_svg.write_text('\n'.join(linea.rstrip() for linea in ruta_svg.read_text(encoding='utf-8').splitlines()) + '\n', encoding='utf-8')
        plt.close(fig)


def main():
    datos = cargar()
    tabla, dias = construir_tabla(datos)
    RESULTADOS.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(RESULTADOS / 'tendencia_temporal.csv', index=False, encoding='utf-8')
    generar(tabla, dias)
    with pd.option_context('display.width', 140, 'display.max_rows', 60):
        print(tabla.to_string(index=False))
    print('Tabla en analisis/resultados/tendencia_temporal.csv; figura en sitio/figuras/tendencia_temporal.svg y .png')


if __name__ == '__main__':
    main()
