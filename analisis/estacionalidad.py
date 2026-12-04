"""Temporalidad: en qué meses aumentan o disminuyen las entradas de cada tipo de vehículo.

Para cada clase de vehículo y cada mes (enero de 2025 a noviembre de 2026) calcula las
entradas promedio por día y las compara con el promedio de esa misma clase en todo el
periodo:
    Diferencia (%) = 100 × (promedio del mes / promedio de la clase en todo el periodo − 1)
Así se ve qué meses están por arriba (más vehículos) o por abajo (menos vehículos) de lo
normal para cada clase, sin que el tamaño de la clase importe.

Solo días completos de 24 horas. Enero de 2025 empieza el día 5 y noviembre de 2026
termina el día 21. Con menos de dos años no se puede separar la temporada de la
tendencia: parte de lo que se ve en 2026 es la caída general frente a 2025.

Uso, desde la raíz del repositorio:
    python analisis/estacionalidad.py
Genera analisis/resultados/estacionalidad_por_clase.csv y sitio/figuras/estacionalidad.svg y .png
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / 'datos'
RESULTADOS = RAIZ / 'analisis' / 'resultados'
FIGURAS = RAIZ / 'sitio' / 'figuras'

MESES = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']
NOMBRES_CLASE = {1: 'Autos, pickups y vans', 6: 'Taxis y FHV', 2: 'Camiones de una unidad',
                 4: 'Autobuses', 5: 'Motocicletas', 3: 'Camiones articulados'}  # orden por volumen
TINTA = '#172d43'
GRIS = '#6b7785'
# Verde = menos vehículos que el promedio; naranja = más (mismos colores que tendencia_temporal.py)
DIVERGENTE = LinearSegmentedColormap.from_list('temporada', ['#1f5f33', '#7fbf8e', '#f7f7f5', '#f5a76c', '#9a3412'])


def cargar():
    datos = pd.read_csv(DATOS / 'mta_entradas_por_hora.csv', parse_dates=['toll_date'])
    assert not datos.duplicated(['toll_date', 'hour_of_day', 'clase_id', 'cruce_id']).any()
    filas = datos.groupby('toll_date').size()
    horas = datos.groupby('toll_date')['hour_of_day'].nunique()
    datos = datos[datos['toll_date'].isin(horas[(horas == 24) & (filas == 1728)].index)].copy()
    datos['periodo'] = datos['toll_date'].dt.to_period('M')
    return datos


def indices(datos):
    """Diferencia (%) del promedio diario de cada mes frente al promedio de todo el periodo."""
    filas = []
    grupos = [('Total', datos)] + [(n, datos[datos['clase_id'] == c]) for c, n in NOMBRES_CLASE.items()]
    for nombre, sub in grupos:
        por_fecha = sub.groupby('toll_date')['crz_entries'].sum()
        promedio_total = por_fecha.mean()
        por_mes = por_fecha.groupby(por_fecha.index.to_period('M'))
        for periodo, valores in por_mes:
            filas.append({'grupo': nombre, 'mes': str(periodo), 'dias': len(valores),
                          'entradas_dia': round(valores.mean(), 1),
                          'promedio_periodo': round(promedio_total, 1),
                          'diferencia_pct': round(100 * (valores.mean() / promedio_total - 1), 2)})
    return pd.DataFrame(filas)


def generar(tabla):
    orden = ['Total'] + list(NOMBRES_CLASE.values())
    matriz = tabla.pivot(index='grupo', columns='mes', values='diferencia_pct').loc[orden]
    meses = list(matriz.columns)
    total = matriz.loc['Total']
    mes_max, mes_min = total.idxmax(), total.idxmin()

    def etiqueta(m):
        anio, num = m.split('-')
        return f'{MESES[int(num) - 1]} {anio}'

    limite = 30  # escala de color fija en ±30%; valores más extremos se ven con el tono máximo
    with plt.rc_context({'font.family': ['Arial', 'DejaVu Sans'], 'svg.fonttype': 'none',
                         'svg.hashsalt': 'estacionalidad-v1'}):
        fig = plt.figure(figsize=(16, 8.4), facecolor='white')
        ax = fig.add_axes([0.165, 0.2, 0.815, 0.56])
        imagen = ax.imshow(matriz.values, aspect='auto', cmap=DIVERGENTE,
                           norm=TwoSlopeNorm(vmin=-limite, vcenter=0, vmax=limite), interpolation='nearest')
        for i, grupo in enumerate(orden):
            for j, m in enumerate(meses):
                v = matriz.loc[grupo, m]
                fuerte = abs(v) > 17
                ax.text(j, i, '0' if round(v) == 0 else f'{v:+.0f}', ha='center', va='center', fontsize=9.5 if grupo != 'Total' else 10,
                        color='white' if fuerte else TINTA, fontweight='bold' if grupo == 'Total' else 'normal')
        ax.axhline(0.5, color='white', lw=4)
        ax.axvline(meses.index('2025-12') + 0.5, color=TINTA, lw=1.2)
        ax.set_xticks(range(len(meses)))
        ax.set_xticklabels([MESES[int(m.split('-')[1]) - 1] for m in meses], fontsize=10, color=TINTA)
        ax.set_yticks(range(len(orden)))
        ax.set_yticklabels(['Todas las clases'] + orden[1:], fontsize=10.5, color=TINTA)
        ax.get_yticklabels()[0].set_fontweight('bold')
        ax.tick_params(length=0)
        for borde in ax.spines.values():
            borde.set_visible(False)
        centro_2025 = (meses.index('2025-12')) / 2
        centro_2026 = (meses.index('2025-12') + 1 + len(meses) - 1) / 2
        for x, texto in ((centro_2025, '2025'), (centro_2026, '2026')):
            ax.text(x, -0.85, texto, ha='center', fontsize=12, fontweight='bold', color=TINTA)

        fig.text(0.04, 0.925, 'Variación mensual de las entradas por tipo de vehículo', fontsize=20,
                 fontweight='bold', color=TINTA)
        fig.text(0.04, 0.885,
                 f'Diferencia (%) de las entradas promedio por día de cada mes frente al promedio de esa clase en todo el periodo. '
                 f'El mes más alto fue {etiqueta(mes_max)} ({total[mes_max]:+.1f}%) y el más bajo {etiqueta(mes_min)} '
                 f'({total[mes_min]:+.1f}%).',
                 fontsize=11.5, color=TINTA)
        fig.text(0.04, 0.852,
                 'Naranja = más entradas que el promedio de esa clase; verde = menos. Con menos de dos años de datos, la temporada '
                 'se mezcla con la caída general de 2026.',
                 fontsize=11, color=GRIS)

        barra = fig.add_axes([0.165, 0.085, 0.3, 0.022])
        cb = fig.colorbar(imagen, cax=barra, orientation='horizontal', ticks=[-30, -15, 0, 15, 30])
        cb.ax.set_xticklabels(['−30% o menos', '−15%', '0 = promedio', '+15%', '+30% o más'])
        cb.outline.set_visible(False)
        cb.ax.tick_params(labelsize=9, colors=GRIS, length=0)
        fig.text(0.04, 0.025,
                 'Fuente: MTA, entradas a la zona de cobro, 684 días completos (5 ene 2025–21 nov 2026). Ene 2025 empieza el día 5 y '
                 'nov 2026 termina el día 21. Motos y camiones articulados tienen pocas entradas: sus porcentajes cambian mucho con pocos vehículos.',
                 fontsize=9, color=GRIS)

        FIGURAS.mkdir(parents=True, exist_ok=True)
        fig.savefig(FIGURAS / 'estacionalidad.svg', facecolor='white', metadata={'Date': None})
        fig.savefig(FIGURAS / 'estacionalidad.png', dpi=150, facecolor='white')
        ruta_svg = FIGURAS / 'estacionalidad.svg'
        ruta_svg.write_text('\n'.join(linea.rstrip() for linea in ruta_svg.read_text(encoding='utf-8').splitlines()) + '\n', encoding='utf-8')
        plt.close(fig)
    return matriz


def main():
    tabla = indices(cargar())
    RESULTADOS.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(RESULTADOS / 'estacionalidad_por_clase.csv', index=False, encoding='utf-8')
    matriz = generar(tabla)
    with pd.option_context('display.width', 220, 'display.max_columns', 30):
        print(matriz.round(1))
    print('Tabla en analisis/resultados/estacionalidad_por_clase.csv; figura en sitio/figuras/estacionalidad.svg y .png')


if __name__ == '__main__':
    main()
