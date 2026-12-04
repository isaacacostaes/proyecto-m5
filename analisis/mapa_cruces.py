"""Plano esquemático: dónde y cuándo entran más vehículos a la zona de cobro.

Combina tres dimensiones del análisis en una figura:
  - Dónde: los 12 cruces sobre un esquema de Manhattan al sur de la calle 60.
    El tamaño del círculo es proporcional a las entradas promedio por día.
  - Quién: cada círculo es una dona con la mezcla de vehículos del cruce
    (autos; taxis y FHV; camiones, autobuses y motos).
  - Cuándo: dos mapas de calor (lunes a viernes y fin de semana) con las
    entradas por hora de cada cruce; un punto marca la hora de mayor flujo.

Importante: mide VOLUMEN de entradas, no congestión. Los datos no incluyen
velocidades ni tiempos de viaje, así que un cruce con muchas entradas no es
necesariamente el más congestionado.

El contorno de Manhattan y la ubicación de los cruces son aproximados
(coordenadas escritas a mano, sin descargar datos geográficos).

Lee:
  - analisis/resultados/perfil_horario_cruce.csv
  - analisis/resultados/perfil_horario_cruce_vehiculo.csv
Uso, desde la raíz del repositorio:
    python analisis/mapa_cruces.py
Genera sitio/figuras/mapa_cruces.svg y sitio/figuras/mapa_cruces.png.
"""
import csv
import math
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Polygon, Wedge, Circle, FancyArrowPatch

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / 'analisis' / 'resultados'
FIGURAS = RAIZ / 'sitio' / 'figuras'
TIPOS = ('Lunes a viernes', 'Fin de semana')
COS_LAT = math.cos(math.radians(40.74))  # corrige la escala este-oeste

TINTA = '#172d43'
GRIS = '#6b7785'
AGUA = '#e6eff6'
TIERRA = '#f1efe9'
MANHATTAN = '#ffffff'
ZONA = '#fdf1d3'       # zona de cobro (ámbar claro, como la tarifa)
# Mezcla de vehículos (mismos colores que la presentación)
GRUPOS = {'Autos, pickups y vans': '#172d43', 'Taxis y FHV': '#a3adb8',
          'Camiones, autobuses y motos': '#c29b5c'}
# Mapa de calor: de ámbar claro (pocas entradas) a ladrillo oscuro (muchas)
CALOR = LinearSegmentedColormap.from_list('calor', ['#fffaf0', '#fde3a7', '#f59f4a', '#c2410c', '#5c1a06'])

# Ubicación aproximada de cada entrada en Manhattan (lat, lon), de dónde llega el tráfico
# y cómo se coloca su etiqueta (desplazamiento en unidades del mapa, alineación).
CRUCES = {
    'East 60th St':                 ((40.7652, -73.9700), 'norte', (0.0040, 0.0068), 'left'),
    'FDR Drive at 60th St':         ((40.7598, -73.9588), 'norte', (0.0060, 0.0010), 'left'),
    'Queensboro Bridge':            ((40.7560, -73.9660), 'este',  (0.0085, -0.0040), 'left'),
    'West 60th St':                 ((40.7685, -73.9845), 'norte', (0.0012, 0.0080), 'left'),
    'West Side Highway at 60th St': ((40.7722, -73.9925), 'norte', (-0.0050, -0.0005), 'right'),
    'Lincoln Tunnel':               ((40.7575, -73.9985), 'oeste', (-0.0070, 0.0000), 'right'),
    'Queens Midtown Tunnel':        ((40.7470, -73.9745), 'este',  (0.0080, -0.0005), 'left'),
    'Holland Tunnel':               ((40.7255, -74.0085), 'oeste', (-0.0068, 0.0000), 'right'),
    'Williamsburg Bridge':          ((40.7178, -73.9840), 'este',  (0.0078, 0.0008), 'left'),
    'Manhattan Bridge':             ((40.7155, -73.9950), 'este',  (0.0070, -0.0045), 'left'),
    'Brooklyn Bridge':              ((40.7118, -74.0045), 'este',  (0.0060, -0.0085), 'left'),
    'Hugh L. Carey Tunnel':         ((40.7040, -74.0145), 'sur',   (-0.0055, 0.0015), 'right'),
}
NOMBRE_CORTO = {'West Side Highway at 60th St': 'West Side Hwy (calle 60)',
                'FDR Drive at 60th St': 'FDR Drive (calle 60)'}

# Contorno aproximado de Manhattan hasta ~calle 75 (lat, lon)
COSTA_OESTE = [(40.7775, -73.9905), (40.7700, -73.9945), (40.7640, -73.9995), (40.7570, -74.0045),
               (40.7500, -74.0080), (40.7420, -74.0095), (40.7330, -74.0105), (40.7250, -74.0115),
               (40.7180, -74.0135), (40.7120, -74.0160), (40.7060, -74.0185), (40.7010, -74.0170),
               (40.7005, -74.0120)]
COSTA_ESTE = [(40.7030, -74.0075), (40.7060, -74.0010), (40.7085, -73.9975), (40.7095, -73.9920),
              (40.7100, -73.9850), (40.7110, -73.9775), (40.7160, -73.9740), (40.7230, -73.9725),
              (40.7300, -73.9730), (40.7360, -73.9745), (40.7420, -73.9715), (40.7480, -73.9685),
              (40.7530, -73.9645), (40.7580, -73.9595), (40.7630, -73.9555), (40.7700, -73.9510),
              (40.7775, -73.9460)]
CALLE_60 = ((40.7597, -73.9585), (40.7718, -73.9937))  # límite norte de la zona (este, oeste)

EXTENSION = (-74.042, -73.938, 40.6955, 40.7805)  # lon min, lon max, lat min, lat max


def xy(lat, lon):
    """Pasa (lat, lon) a coordenadas del dibujo, con la escala este-oeste corregida."""
    return lon * COS_LAT, lat


def leer_csv(nombre):
    with (RESULTADOS / nombre).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def cargar():
    """Perfil horario por cruce y mezcla de vehículos por cruce (promedio por día, 684 días)."""
    perfil = defaultdict(dict)  # perfil[cruce][tipo] = [24 valores]
    dias = {}
    for f in leer_csv('perfil_horario_cruce.csv'):
        perfil[f['detection_group']].setdefault(f['tipo_dia'], [0.0] * 24)
        perfil[f['detection_group']][f['tipo_dia']][int(f['hour_of_day'])] = float(f['promedio_entradas'])
        dias[f['tipo_dia']] = int(f['dias_observados'])
    assert set(perfil) == set(CRUCES), 'los cruces del CSV no coinciden con el esquema'
    total_dias = sum(dias.values())

    mezcla = defaultdict(lambda: defaultdict(float))
    for f in leer_csv('perfil_horario_cruce_vehiculo.csv'):
        grupo = f['vehiculo'] if f['vehiculo'] in GRUPOS else 'Camiones, autobuses y motos'
        mezcla[f['detection_group']][grupo] += float(f['promedio_entradas']) * dias[f['tipo_dia']] / total_dias

    por_dia = {c: sum(sum(perfil[c][t]) * dias[t] for t in TIPOS) / total_dias for c in perfil}
    for c in perfil:  # la mezcla por clase debe sumar el total del cruce
        assert abs(sum(mezcla[c].values()) - por_dia[c]) < 1e-6 * por_dia[c]
    return perfil, mezcla, por_dia, dias


def hora_pico(valores):
    h = max(range(24), key=lambda i: valores[i])
    return h


def dibujar_mapa(ax, perfil, mezcla, por_dia):
    lon0, lon1, lat0, lat1 = EXTENSION
    ax.set_facecolor(AGUA)
    # Tierra: Nueva Jersey al oeste del Hudson; Brooklyn y Queens al este del East River
    nj = [xy(lat, lon - 0.0135) for lat, lon in COSTA_OESTE[:-2]]
    nj = [xy(lat1 + 0.01, lon0 - 0.01)] + nj + [xy(lat0 - 0.01, -74.0330 - 0.004), xy(lat0 - 0.01, lon0 - 0.01)]
    ax.add_patch(Polygon(nj, closed=True, fc=TIERRA, ec='none', zorder=1))
    este = [(40.6900, -73.9985), (40.6980, -73.9975), (40.7020, -73.9905)] + \
           [(lat, lon + 0.0072) for lat, lon in COSTA_ESTE[4:]]
    bq = [xy(lat, lon) for lat, lon in este] + [xy(lat1 + 0.01, lon1 + 0.01), xy(lat0 - 0.01, lon1 + 0.01)]
    ax.add_patch(Polygon(bq, closed=True, fc=TIERRA, ec='none', zorder=1))

    # Manhattan completo y la zona de cobro (al sur de la calle 60)
    contorno = COSTA_OESTE + COSTA_ESTE
    ax.add_patch(Polygon([xy(*p) for p in contorno], closed=True, fc=MANHATTAN, ec='#c9d1da', lw=0.8, zorder=2))
    (la_e, lo_e), (la_w, lo_w) = CALLE_60

    def al_sur(lat, lon):  # True si el punto queda al sur de la línea de la calle 60
        lat_linea = la_e + (lon - lo_e) * (la_w - la_e) / (lo_w - lo_e)
        return lat < lat_linea

    zona = [p for p in COSTA_OESTE if al_sur(*p)] + [p for p in COSTA_ESTE if al_sur(*p)]
    zona = [CALLE_60[1]] + zona + [CALLE_60[0]]
    ax.add_patch(Polygon([xy(*p) for p in zona], closed=True, fc=ZONA, ec='none', zorder=3))
    ax.plot(*zip(xy(*CALLE_60[0]), xy(*CALLE_60[1])), color='#b7791f', lw=1.6, ls=(0, (4, 2)), zorder=4)
    xm, ym = xy(40.7685, -73.9735)
    ax.text(xm + 0.0012, ym + 0.0018, 'calle 60', rotation=31, fontsize=8.5, color='#8a6a1f', zorder=5)

    # Rótulos geográficos
    for (lat, lon), texto, kw in [((40.7655, -74.0345), 'NUEVA\nJERSEY', {}),
                                  ((40.7330, -73.9545), 'BROOKLYN /\nQUEENS', {}),
                                  ((40.7160, -74.0215), 'Río Hudson', {'rotation': 80, 'style': 'italic'}),
                                  ((40.7270, -73.9690), 'East River', {'rotation': 80, 'style': 'italic'}),
                                  ((40.7360, -73.9905), 'MANHATTAN\nzona de cobro', {})]:
        x, y = xy(lat, lon)
        estilo = dict(ha='center', va='center', fontsize=9, color='#8b97a3', zorder=5)
        if texto.startswith('MANHATTAN'):
            estilo.update(color='#8a6a1f', fontweight='bold', fontsize=9.5)
        estilo.update(kw)
        ax.text(x, y, texto, **estilo)

    # Donas: tamaño = entradas por día; porciones = mezcla de vehículos
    maximo = max(por_dia.values())
    r_max = 0.0034
    llegada = {'norte': (0, 1), 'sur': (0, -1), 'este': (1, 0), 'oeste': (-1, 0)}
    for cruce, ((lat, lon), origen, (dx, dy), alineacion) in CRUCES.items():
        x, y = xy(lat, lon)
        r = r_max * math.sqrt(por_dia[cruce] / maximo)
        ux, uy = llegada[origen]
        ax.add_patch(FancyArrowPatch((x + ux * (r + 0.0042), y + uy * (r + 0.0042)), (x + ux * (r + 0.0004), y + uy * (r + 0.0004)),
                                     arrowstyle='-|>', mutation_scale=9, color='#7d8894', lw=1.1, zorder=6))
        inicio = 90
        for grupo, color in GRUPOS.items():
            angulo = 360 * mezcla[cruce][grupo] / por_dia[cruce]
            ax.add_patch(Wedge((x, y), r, inicio - angulo, inicio, width=r * 0.45, fc=color, ec='white', lw=0.6, zorder=7))
            inicio -= angulo
        ax.add_patch(Circle((x, y), r * 0.55, fc='white', ec='none', zorder=7))
        pico = hora_pico(perfil[cruce]['Lunes a viernes'])
        nombre = NOMBRE_CORTO.get(cruce, cruce)
        ax.annotate(f'{nombre}\n{por_dia[cruce] / 1000:.1f} mil/día · pico L–V {pico:02d}–{pico + 1:02d} h',
                    xy=(x, y), xytext=(x + dx, y + dy), ha=alineacion, va='center', fontsize=8.6, color=TINTA,
                    linespacing=1.25, zorder=8,
                    arrowprops=dict(arrowstyle='-', color='#b5bec8', lw=0.7, shrinkA=0, shrinkB=2))

    # Leyenda de tamaño
    for i, valor in enumerate((20000, 40000, 70000)):
        r = r_max * math.sqrt(valor / maximo)
        x, y = xy(40.6985, -73.9690 + i * 0.0105)
        ax.add_patch(Circle((x, y + r), r, fc='none', ec='#7d8894', lw=0.9, zorder=8))
        ax.text(x, y - 0.0012, f'{valor // 1000} mil', ha='center', va='top', fontsize=8, color=GRIS, zorder=8)
    x, y = xy(40.7070, -73.9715)
    ax.text(x, y, 'Tamaño: entradas por día', fontsize=8.3, color=GRIS, zorder=8)

    ax.set_xlim(lon0 * COS_LAT, lon1 * COS_LAT)
    ax.set_ylim(lat0, lat1)
    ax.set_aspect('equal')
    ax.set_xticks([])
    ax.set_yticks([])
    for borde in ax.spines.values():
        borde.set_visible(False)


def dibujar_calor(ax, perfil, orden, tipo, vmax, mostrar_horas):
    matriz = [perfil[c][tipo] for c in orden]
    imagen = ax.imshow(matriz, aspect='auto', cmap=CALOR, vmin=0, vmax=vmax, interpolation='nearest',
                       extent=(0, 24, len(orden), 0))
    for i, c in enumerate(orden):  # punto en la hora de mayor flujo
        h = hora_pico(perfil[c][tipo])
        ax.plot(h + 0.5, i + 0.5, 'o', ms=4.2, mfc='white', mec=TINTA, mew=0.9)
    inicio = 5 if tipo == 'Lunes a viernes' else 9
    for x in (inicio, 21):
        ax.axvline(x, color=TINTA, lw=1.1, ls=(0, (3, 2)))
    ax.text(inicio + (21 - inicio) / 2, -0.25, 'tarifa alta (Peak)', ha='center', va='bottom', fontsize=8.5, color='#8a6a1f')
    ax.set_yticks([i + 0.5 for i in range(len(orden))])
    ax.set_yticklabels([NOMBRE_CORTO.get(c, c) for c in orden], fontsize=8.6, color=TINTA)
    ax.set_xticks(range(0, 25, 3))
    ax.set_xticklabels([f'{h:02d}' for h in range(0, 25, 3)] if mostrar_horas else [], fontsize=8.6, color=GRIS)
    ax.tick_params(length=0)
    ax.set_title(f'{tipo}', loc='left', fontsize=11, fontweight='bold', color=TINTA, pad=16, x=-0.42)
    for borde in ax.spines.values():
        borde.set_visible(False)
    return imagen


def generar(perfil, mezcla, por_dia, dias):
    orden = sorted(por_dia, key=lambda c: -por_dia[c])
    total = sum(por_dia.values())
    primero = orden[0]
    pico_primero = hora_pico(perfil[primero]['Lunes a viernes'])
    temprano = min(orden, key=lambda c: hora_pico(perfil[c]['Lunes a viernes']))
    pico_temprano = hora_pico(perfil[temprano]['Lunes a viernes'])
    vmax = max(max(perfil[c][t]) for c in orden for t in TIPOS)

    with plt.rc_context({'font.family': ['Arial', 'DejaVu Sans'], 'svg.fonttype': 'none',
                         'svg.hashsalt': 'mapa-cruces-v1'}):
        fig = plt.figure(figsize=(16, 9.6), facecolor='white')
        ax_mapa = fig.add_axes([0.015, 0.045, 0.48, 0.765])
        ax_lv = fig.add_axes([0.655, 0.475, 0.33, 0.27])
        ax_fs = fig.add_axes([0.655, 0.125, 0.33, 0.27])

        dibujar_mapa(ax_mapa, perfil, mezcla, por_dia)
        dibujar_calor(ax_lv, perfil, orden, 'Lunes a viernes', vmax, True)
        imagen = dibujar_calor(ax_fs, perfil, orden, 'Fin de semana', vmax, True)
        ax_fs.set_xlabel('Hora local de Nueva York', fontsize=9.5, color=TINTA)
        ax_lv.set_xlabel('Hora local de Nueva York', fontsize=9.5, color=TINTA)

        fig.text(0.03, 0.945, 'Dónde y cuándo entran más vehículos a la zona de cobro de Nueva York',
                 fontsize=20, fontweight='bold', color=TINTA)
        fig.text(0.03, 0.905,
                 f'{primero} recibe más entradas ({100 * por_dia[primero] / total:.0f}% del total), con su máximo entre semana '
                 f'a las {pico_primero:02d}–{pico_primero + 1:02d} h; {temprano} es el que llega antes, a las '
                 f'{pico_temprano:02d}–{pico_temprano + 1:02d} h.',
                 fontsize=12, color=TINTA)
        fig.text(0.03, 0.872, 'Mide volumen de entradas, no congestión: los datos no incluyen velocidades ni tiempos de viaje.',
                 fontsize=11, color='#c2410c')

        fig.text(0.53, 0.825, '¿Cuándo? Entradas por hora en cada cruce (ordenados de mayor a menor)',
                 fontsize=12.5, fontweight='bold', color=TINTA)
        fig.text(0.53, 0.797, '● = hora con más entradas en ese cruce. Misma escala de color en ambos paneles.', fontsize=9.5, color=GRIS)
        fig.text(0.03, 0.825, '¿Dónde y quién? Cada dona es un cruce: tamaño = entradas por día; color = tipo de vehículo',
                 fontsize=12.5, fontweight='bold', color=TINTA)

        barra = fig.add_axes([0.655, 0.045, 0.22, 0.012])
        cb = fig.colorbar(imagen, cax=barra, orientation='horizontal')
        cb.outline.set_visible(False)
        cb.ax.tick_params(labelsize=8.5, colors=GRIS, length=0)
        cb.ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f'{v:,.0f}'))
        fig.text(0.88, 0.047, 'entradas por hora', fontsize=9, color=GRIS, va='center')

        leyenda = [Patch(facecolor=c, edgecolor='none', label=g) for g, c in GRUPOS.items()]
        leyenda.append(Line2D([], [], color='#7d8894', marker='>', lw=1, ms=5, label='Dirección de llegada'))
        ax_mapa.legend(handles=leyenda, loc='center left', bbox_to_anchor=(0.0, 0.50), frameon=True, framealpha=0.92,
                       edgecolor='none', fontsize=9, title='Mezcla de vehículos', title_fontsize=9.5)
        fig.text(0.03, 0.008,
                 f'Fuente: MTA, {sum(dias.values())} días completos (5 ene 2025–21 nov 2026). Promedios por día ponderan '
                 'entre semana y fin de semana por su número de días. Contorno y ubicación de los cruces aproximados.',
                 fontsize=8.8, color=GRIS)

        FIGURAS.mkdir(parents=True, exist_ok=True)
        fig.savefig(FIGURAS / 'mapa_cruces.svg', facecolor='white', metadata={'Date': None})
        fig.savefig(FIGURAS / 'mapa_cruces.png', dpi=150, facecolor='white')
        ruta_svg = FIGURAS / 'mapa_cruces.svg'
        ruta_svg.write_text('\n'.join(linea.rstrip() for linea in ruta_svg.read_text(encoding='utf-8').splitlines()) + '\n', encoding='utf-8')
        plt.close(fig)
    return orden


def main():
    perfil, mezcla, por_dia, dias = cargar()
    orden = generar(perfil, mezcla, por_dia, dias)
    for c in orden:
        lv = hora_pico(perfil[c]['Lunes a viernes'])
        fs = hora_pico(perfil[c]['Fin de semana'])
        autos = 100 * mezcla[c]['Autos, pickups y vans'] / por_dia[c]
        taxis = 100 * mezcla[c]['Taxis y FHV'] / por_dia[c]
        print(f'{c:<30} {por_dia[c]:>8,.0f}/día  pico L–V {lv:02d} h  FdS {fs:02d} h  autos {autos:4.1f}%  taxis {taxis:4.1f}%')
    print('Figura guardada en sitio/figuras/mapa_cruces.svg y .png')


if __name__ == '__main__':
    main()
