"""Evolución mensual de entradas; usa exclusivamente los CSV locales del curso."""
from pathlib import Path
import calendar
import hashlib
import shutil
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

RAIZ = Path(__file__).resolve().parents[1]
NOMBRES = {1: 'Autos, pickups y vans', 2: 'Camiones de una unidad',
           3: 'Camiones articulados', 4: 'Autobuses', 5: 'Motocicletas', 6: 'Taxis y FHV'}

def huella(ruta):
    return hashlib.sha256(ruta.read_bytes()).hexdigest()

def main():
    datos = RAIZ / 'datos'
    resultados = RAIZ / 'analisis' / 'resultados'
    figuras = RAIZ / 'sitio' / 'figuras'
    descargas = RAIZ / 'sitio' / 'datos'
    for carpeta in (resultados, figuras, descargas):
        carpeta.mkdir(parents=True, exist_ok=True)
    originales = {p: huella(p) for p in datos.glob('*.csv')}
    d = pd.read_csv(datos / 'mta_entradas_por_hora.csv', parse_dates=['toll_date'])
    claves = ['toll_date', 'hour_of_day', 'clase_id', 'cruce_id']
    assert not d.duplicated(claves).any(), 'Claves duplicadas'
    assert not d[claves + ['crz_entries']].isna().any().any(), 'Datos faltantes'
    assert (d.crz_entries >= 0).all() and (d.crz_entries % 1 == 0).all()
    assert set(d.clase_id) == set(NOMBRES) and d.cruce_id.nunique() == 12
    assert set(d.hour_of_day) == set(range(24))
    por_dia = d.groupby('toll_date').agg(filas=('crz_entries', 'size'), horas=('hour_of_day', 'nunique'))
    completos = por_dia.index[(por_dia.filas == 24 * 72) & (por_dia.horas == 24)]
    assert set(por_dia.index) == set(pd.date_range(d.toll_date.min(), d.toll_date.max())), 'Faltan fechas'
    excluidos = por_dia.index.difference(completos)
    diario = d[d.toll_date.isin(completos)].groupby(['toll_date', 'clase_id']).crz_entries.sum().unstack()
    diario[0] = diario.sum(axis=1)
    assert diario[0].sum() == d.loc[d.toll_date.isin(completos), 'crz_entries'].sum()
    periodo = diario.index.to_period('M')
    medias = diario.groupby(periodo).mean().sort_index()
    conteos = diario.groupby(periodo).size()
    assert np.allclose(medias[0], medias[list(NOMBRES)].sum(axis=1))
    cobertura = d.groupby(d.toll_date.dt.to_period('M')).toll_date.agg(['min', 'max'])
    calendario_completo = {m: (r['min'].day == 1 and r['max'].day == calendar.monthrange(m.year, m.month)[1])
                           for m, r in cobertura.iterrows()}
    filas = []
    for mes in medias.index:
        for clase in [0, *NOMBRES]:
            filas.append(dict(mes=str(mes), clase_id=clase, vehiculo=NOMBRES.get(clase, 'Total'),
                              entradas_promedio_dia=float(medias.loc[mes, clase]),
                              dias_incluidos=int(conteos.loc[mes]), dias_calendario=mes.days_in_month,
                              dias_observados=int(por_dia.index.to_period('M').tolist().count(mes)),
                              cobertura_calendario_completa=calendario_completo[mes]))
    tabla = pd.DataFrame(filas)
    tabla.to_csv(resultados / 'temporalidad_mensual.csv', index=False, encoding='utf-8-sig')
    diario.rename(columns={0: 'Total', **NOMBRES}).to_csv(resultados / 'entradas_diarias_temporalidad.csv', encoding='utf-8-sig')
    etiquetas = [f'{m.month:02d}/{str(m.year)[2:]}' for m in medias.index]
    x = np.arange(len(medias))
    parciales = [i for i, m in enumerate(medias.index) if not calendario_completo[m]]
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'svg.fonttype': 'none', 'svg.hashsalt': 'temporalidad-mensual-v1'})
    def dibujar(ax, clase):
        y = medias[clase].to_numpy()
        ax.plot(x, y, color='#006b76', marker='o', markersize=4, linewidth=2)
        for i in parciales:
            ax.scatter(i, y[i], facecolors='white', edgecolors='#bc520c', s=85, linewidths=2, zorder=4)
        ax.set_ylim(0, max(y) * 1.12)
        ax.set_xticks(x[::2], [etiquetas[i] for i in x[::2]], rotation=40, ha='right')
        ax.yaxis.set_major_formatter(FuncFormatter(lambda valor, _: f'{valor:,.0f}'.replace(',', ' ')))
        ax.set_ylabel('Entradas promedio por día')
        ax.set_xlabel('Mes / año')
        ax.set_title(NOMBRES.get(clase, 'Total de las seis clases'), loc='left', fontweight='bold')
        ax.grid(axis='y', alpha=.22)
        ax.spines[['top', 'right']].set_visible(False)
    primero, ultimo = medias.index[0], medias.index[-1]
    def cambio(a, b, clase):
        return 100 * (medias.loc[b, clase] / medias.loc[a, clase] - 1) if medias.loc[a, clase] else np.nan
    fig, ax = plt.subplots(figsize=(12, 6))
    dibujar(ax, 0)
    fig.suptitle('Evolución mensual de las entradas a la zona de cobro', fontweight='bold', fontsize=17)
    fig.text(.08, .025, 'El promedio mensual fluctúa durante el periodo. Cada fecha incluida tiene igual peso.\nCírculos naranjas: meses con cobertura parcial. Fuente: MTA, CSV locales.\nEntradas a la zona; se excluyen vías excluidas del cobro y días de 23 horas.', fontsize=10)
    fig.tight_layout(rect=(0, .12, 1, .94))
    for extension in ('png', 'svg'):
        fig.savefig(figuras / f'temporalidad_mensual_total.{extension}', dpi=180, facecolor='white', metadata={'Date': None} if extension == 'svg' else None)
        if extension == 'svg':
            ruta_svg = figuras / 'temporalidad_mensual_total.svg'
            ruta_svg.write_text('\n'.join(linea.rstrip() for linea in ruta_svg.read_text(encoding='utf-8').splitlines()) + '\n', encoding='utf-8')
    plt.close(fig)
    fig, axes = plt.subplots(3, 2, figsize=(13, 13))
    for ax, clase in zip(axes.flat, NOMBRES):
        dibujar(ax, clase)
    fig.suptitle('Evolución mensual por tipo de vehículo', fontsize=18, fontweight='bold')
    fig.text(.06, .015, 'Las clases presentan evoluciones distintas. Cada panel usa su propia escala vertical, desde cero.\nCírculos naranjas: cobertura parcial. Promedios de días completos; fuente: MTA, CSV locales.\nLas entradas no equivalen a vehículos únicos.', fontsize=10)
    fig.tight_layout(rect=(0, .06, 1, .96), h_pad=2)
    for extension in ('png', 'svg'):
        fig.savefig(figuras / f'temporalidad_mensual_vehiculos.{extension}', dpi=160, facecolor='white', metadata={'Date': None} if extension == 'svg' else None)
        if extension == 'svg':
            ruta_svg = figuras / 'temporalidad_mensual_vehiculos.svg'
            ruta_svg.write_text('\n'.join(linea.rstrip() for linea in ruta_svg.read_text(encoding='utf-8').splitlines()) + '\n', encoding='utf-8')
    plt.close(fig)
    enteros = [m for m in medias.index if calendario_completo[m]]
    comparaciones = []
    for etiqueta, a, b in [('Extremos disponibles (meses parciales)', primero, ultimo),
                           ('Primer y último mes calendario completos', enteros[0], enteros[-1])]:
        for clase in [0, *NOMBRES]:
            comparaciones.append(dict(comparacion=etiqueta, mes_inicial=str(a), mes_final=str(b),
                vehiculo=NOMBRES.get(clase, 'Total'), promedio_inicial=float(medias.loc[a, clase]),
                promedio_final=float(medias.loc[b, clase]), cambio_pct=float(cambio(a, b, clase))))
    comparacion = pd.DataFrame(comparaciones)
    comparacion.to_csv(resultados / 'comparacion_temporalidad.csv', index=False, encoding='utf-8-sig')
    texto = ['# Temporalidad: promedio diario por mes', '',
        f'Cobertura: {d.toll_date.min():%d/%m/%Y}–{d.toll_date.max():%d/%m/%Y}. '
        f'{len(completos)} días incluidos; {len(excluidos)} excluidos: ' + ', '.join(f'{f:%d/%m/%Y}' for f in excluidos) + '.', '',
        'Se suma `crz_entries` por fecha en los doce cruces y se calcula la media de las fechas incluidas en cada mes. '
        'Se repite por cada una de las seis clases y para el total. No se usa `excluded_roadway_entries`. '
        'Se conserva la muestra principal de días con 24 horas y 72 combinaciones por hora. No se imputa ni se anualiza.', '',
        'Enero de 2025 cubre desde el día 5 y noviembre de 2026 hasta el día 21. '
        'Los meses con cambio de horario pierden un día de 23 horas, aunque su cobertura calendario sea completa.', '',
        '| Comparación | Vehículo | Inicial (entradas/día) | Final (entradas/día) | Cambio |',
        '|---|---|---:|---:|---:|']
    for r in comparaciones:
        texto.append(f"| {r['mes_inicial']} a {r['mes_final']} | {r['vehiculo']} | {r['promedio_inicial']:,.2f} | {r['promedio_final']:,.2f} | {r['cambio_pct']:+.2f}% |")
    texto += ['', 'Cambio (%) = 100 × (promedio final / promedio inicial − 1). '
        'No se promedian cambios diarios. Un cambio entre extremos no prueba una tendencia continua.', '',
        'Los promedios mensuales pueden reflejar estacionalidad y distintas proporciones de días hábiles, fines de semana y festivos. '
        'No hay periodo previo al programa ni contrafactual. Esta comparación describe entradas y no mide congestión o el efecto causal del peaje.', '',
        'Reproducir: `python analisis/temporalidad_mensual.py`. Figuras en `sitio/figuras/temporalidad_mensual_*.png` y `.svg`.']
    (resultados / 'temporalidad_mensual.md').write_text('\n'.join(texto) + '\n', encoding='utf-8')
    for nombre in ('temporalidad_mensual.csv', 'comparacion_temporalidad.csv'):
        shutil.copyfile(resultados / nombre, descargas / nombre)
    assert originales == {p: huella(p) for p in originales}, 'Se modificaron los datos originales'
    print(comparacion[comparacion.vehiculo == 'Total'].to_string(index=False))
    print(f'Validados {len(tabla)} promedios mensuales; {len(completos)} días completos. Datos originales sin cambios.')

if __name__ == '__main__':
    main()
