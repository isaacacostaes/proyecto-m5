"""Gráfica que resume el objetivo del proyecto en una sola figura.

Une las tres piezas del trabajo:
  1. Cómo se mueve el día (perfil horario de autos, con las fronteras de Peak,
     y en gris la segunda clase con más entradas como contexto).
  2. Qué predice el modelo (menos entradas al iniciar Peak, más al terminar).
  3. Qué muestran los datos para las seis clases (cambio % de la hora anterior a la posterior).

Lee solo resultados ya calculados por analizar_congestion.py:
  - analisis/resultados/perfil_horario_vehiculo.csv
  - analisis/resultados/cambios_por_vehiculo.csv
No calcula métricas nuevas: cuenta cuántos cambios tienen el signo que predice el precio.

Uso, desde la raíz del repositorio:
    python analisis/grafica_objetivo.py
Genera sitio/figuras/resumen_objetivo.svg y sitio/figuras/resumen_objetivo.png.
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / 'analisis' / 'resultados'
FIGURAS = RAIZ / 'sitio' / 'figuras'

TIPOS = ('Lunes a viernes', 'Fin de semana')
# Colores con significado:
#   - Tipo de día con la paleta del metro de Nueva York (MTA): azul de las líneas A/C/E para
#     lunes a viernes (traslados al trabajo) y naranja de las líneas B/D/F/M para fin de semana.
#   - Tarifa alta (Peak) sombreada en ámbar: es la franja en que se paga más.
#   - Verde solo para lo que coincide con la predicción del modelo.
COLOR = {'Lunes a viernes': '#0039a6', 'Fin de semana': '#ff6319'}
COLOR_TEXTO = {'Lunes a viernes': '#0039a6', 'Fin de semana': '#c2410c'}  # naranja más oscuro para leer texto
TINTA = '#172d43'
GRIS = '#6b7785'
ZONA = '#e3f3e7'      # zona que predice el precio
VERDE = '#2f7d45'
PEAK = '#fff6e0'       # Peak solo entre semana (05–09)
PEAK_AMBOS = '#fdebc0' # Peak en ambos tipos de día (09–21)

# Orden de las filas; taxis/FHV al final como referencia (su cargo no cambia entre franjas).
CLASES = [
    (1, 'Autos, pickups y vans'),
    (2, 'Camiones de una unidad'),
    (3, 'Camiones articulados'),
    (4, 'Autobuses'),
    (5, 'Motocicletas'),
    (6, 'Taxis y FHV*'),
]
CLASE_REFERENCIA = 6


def leer_csv(nombre):
    with (RESULTADOS / nombre).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def cargar_perfiles():
    """Promedio de entradas por hora de cada clase y tipo de día: {clase: {tipo: [24 valores]}}.

    También devuelve las clases ordenadas por entradas promedio por día (ponderando
    los tipos de día por su número de días), de mayor a menor.
    """
    filas = leer_csv('perfil_horario_vehiculo.csv')
    perfiles, nombres, dias = {}, {}, {}
    for clase in range(1, 7):
        perfiles[clase] = {}
        for tipo in TIPOS:
            grupo = sorted((f for f in filas if int(f['clase_id']) == clase and f['tipo_dia'] == tipo),
                           key=lambda f: int(f['hour_of_day']))
            assert [int(f['hour_of_day']) for f in grupo] == list(range(24)), 'faltan horas en el perfil'
            perfiles[clase][tipo] = [float(f['promedio_entradas']) for f in grupo]
            nombres[clase] = grupo[0]['vehiculo']
            dias[tipo] = int(grupo[0]['dias_observados'])
    total_dias = sum(dias.values())
    por_dia = {c: sum(sum(perfiles[c][t]) * dias[t] for t in TIPOS) / total_dias for c in perfiles}
    orden = sorted(por_dia, key=lambda c: -por_dia[c])
    return perfiles, nombres, orden


def cargar_cambios():
    """Cambio % de una hora en cada frontera: {(clase, tipo, 'Inicio Peak'|'Fin Peak'): pct}."""
    cambios = {}
    for f in leer_csv('cambios_por_vehiculo.csv'):
        if int(f['ventana_horas']) != 1:
            continue
        cambios[(int(f['clase_id']), f['tipo_dia'], f['cambio'])] = float(f['variacion_pct'])
    assert len(cambios) == 6 * 2 * 2, 'se esperaban 24 comparaciones de una hora'
    return cambios


def coincide_con_prediccion(frontera, pct):
    """Predicción del precio (lo demás constante): baja al iniciar Peak, sube al terminar."""
    return pct < 0 if frontera == 'Inicio Peak' else pct > 0


def contar_coincidencias(cambios):
    con_peaje = [(k, v) for k, v in cambios.items() if k[0] != CLASE_REFERENCIA]
    aciertos = sum(coincide_con_prediccion(k[2], v) for k, v in con_peaje)
    return aciertos, len(con_peaje)


def panel_perfil(ax, perfil, cambios, perfil_segunda, nombre_segunda):
    horas = [h + 0.5 for h in range(24)]  # cada punto al centro de su hora
    ax.axvspan(5, 21, color=PEAK, zorder=0)
    ax.axvspan(9, 21, color=PEAK_AMBOS, zorder=0)
    ax.text(7, 20.6, 'Tarifa alta\nsolo L–V', ha='center', va='top', fontsize=9, color='#8a6a1f')
    ax.text(15, 20.6, 'Tarifa alta (Peak) · ambos tipos de día', ha='center', va='top', fontsize=9, color='#8a6a1f')
    for x in (5, 9, 21):
        ax.axvline(x, color='#c9a85a', lw=0.9, ls=(0, (3, 3)), zorder=1)

    # Segunda clase con más entradas, en gris, como contexto de volumen
    for tipo in TIPOS:
        estilo = '-' if tipo == TIPOS[0] else (0, (5, 2.5))
        ax.plot(horas, [v / 1000 for v in perfil_segunda[tipo]], color='#a3adb8', lw=1.8, ls=estilo, zorder=2)
    ax.text(12.6, 5.3, f'{nombre_segunda}\n2.ª clase en entradas', ha='left', va='top',
            fontsize=9.5, color='#7d8894')

    for tipo in TIPOS:
        valores = [v / 1000 for v in perfil[tipo]]
        estilo = '-' if tipo == TIPOS[0] else (0, (5, 2.5))
        ax.plot(horas, valores, color=COLOR[tipo], lw=2.4, ls=estilo, zorder=3)

    # Etiquetas de cambio en las fronteras de autos
    notas = [
        ('Lunes a viernes', 'Inicio Peak', 5, (1.0, 13.5)),
        ('Fin de semana', 'Inicio Peak', 9, (10.9, 3.4)),
        ('Lunes a viernes', 'Fin Peak', 21, (18.2, 2.2)),
        ('Fin de semana', 'Fin Peak', 21, (21.6, 15.6)),
    ]
    for tipo, frontera, hora, (xt, yt) in notas:
        y = perfil[tipo][hora] / 1000
        pct = cambios[(1, tipo, frontera)]
        ax.plot(hora + 0.5, y, 'o', ms=6.5, color=COLOR[tipo], mec='white', mew=1.2, zorder=4)
        ax.annotate(f'{pct:+.1f}%', xy=(hora + 0.5, y), xytext=(xt, yt), fontsize=10.5,
                    fontweight='bold', color=COLOR_TEXTO[tipo],
                    arrowprops=dict(arrowstyle='-', color=COLOR[tipo], lw=0.9), zorder=5)

    ax.set_xlim(0, 24)
    ax.set_ylim(0, 21)
    ax.set_xticks([0, 5, 9, 12, 15, 18, 21, 24])
    ax.set_xticklabels(['00', '05', '09', '12', '15', '18', '21', '24'])
    ax.set_xlabel('Hora local de Nueva York', fontsize=10.5, color=TINTA)
    ax.set_ylabel('Miles de entradas por hora', fontsize=10.5, color=TINTA)
    ax.set_title('①  El ritmo del día: autos, pickups y vans (color)', loc='left', fontsize=13,
                 fontweight='bold', color=TINTA, pad=26)
    ax.text(0, 1.035, 'Promedio por hora, suma de los 12 cruces. % de autos = hora posterior vs. anterior a la frontera.',
            transform=ax.transAxes, fontsize=9.5, color=GRIS)
    ax.grid(axis='y', color='#e5e9ee', lw=0.8)
    ax.set_axisbelow(True)


def panel_cambios(ax, cambios, frontera, limites, titulo, subtitulo, etiquetas_filas):
    n = len(CLASES)
    ys = list(range(n))[::-1]  # primera clase arriba
    izq, der = limites
    if frontera == 'Inicio Peak':
        ax.axvspan(izq, 0, color=ZONA, zorder=0)
        ax.text(izq + (0 - izq) / 2, n - 0.35, 'predicción:\nbajan', ha='center', va='bottom',
                fontsize=9, color=VERDE, fontweight='bold')
    else:
        ax.axvspan(0, der, color=ZONA, zorder=0)
        ax.text(der / 2, n - 0.35, 'predicción:\nsuben', ha='center', va='bottom',
                fontsize=9, color=VERDE, fontweight='bold')
    ax.axvline(0, color='#7d8a97', lw=1, zorder=1)
    ax.axhline(0.5, color='#b9c2cc', lw=0.8, ls=(0, (2, 2)), zorder=1)

    for y, (clase, _) in zip(ys, CLASES):
        ax.axhline(y, color='#edf0f3', lw=0.8, zorder=1)
        lv = cambios[(clase, 'Lunes a viernes', frontera)]
        fs = cambios[(clase, 'Fin de semana', frontera)]
        ax.plot([lv, fs], [y, y], color='#c4ccd5', lw=1.4, zorder=2)
        for tipo, valor, desplazamiento in (('Lunes a viernes', lv, 0.27), ('Fin de semana', fs, -0.29)):
            relleno = COLOR[tipo] if clase != CLASE_REFERENCIA else 'white'
            ax.plot(valor, y, 'o', ms=9, mfc=relleno, mec=COLOR[tipo], mew=1.8, zorder=3)
            acierto = clase != CLASE_REFERENCIA and coincide_con_prediccion(frontera, valor)
            texto = f'{valor:+.0f}%' if abs(valor) >= 10 else f'{valor:+.1f}%'
            if acierto:
                texto += ' ✓'
            # Etiqueta a la derecha salvo que el punto esté cerca del borde derecho
            a_la_derecha = valor < izq + 0.78 * (der - izq)
            ax.text(valor + (1 if a_la_derecha else -1) * 0.025 * (der - izq), y + desplazamiento,
                    texto, ha='left' if a_la_derecha else 'right', va='center', fontsize=9,
                    color=VERDE if acierto else COLOR_TEXTO[tipo], fontweight='bold' if acierto else 'normal',
                    zorder=4)

    ax.set_ylim(-0.6, n + 0.55)
    ax.set_xlim(izq, der)
    ax.set_yticks(ys)
    ax.set_yticklabels([e for _, e in CLASES] if etiquetas_filas else [])
    ax.tick_params(axis='y', length=0, labelsize=10.5, labelcolor=TINTA)
    ax.set_xlabel('Cambio de entradas por hora (%)', fontsize=10.5, color=TINTA)
    ax.set_title(titulo, loc='left', fontsize=13, fontweight='bold', color=TINTA, pad=26)
    ax.text(0, 1.035, subtitulo, transform=ax.transAxes, fontsize=9.5, color=GRIS)


def generar(perfiles, nombres, orden, cambios):
    aciertos, total = contar_coincidencias(cambios)
    with plt.rc_context({'font.family': ['Arial', 'DejaVu Sans'], 'svg.fonttype': 'none',
                         'svg.hashsalt': 'resumen-objetivo-v1', 'axes.edgecolor': '#c4ccd5',
                         'xtick.color': GRIS, 'ytick.color': GRIS, 'xtick.labelsize': 9.5,
                         'ytick.labelsize': 9.5, 'axes.spines.top': False, 'axes.spines.right': False}):
        fig = plt.figure(figsize=(16, 9), facecolor='white')
        rejilla = fig.add_gridspec(1, 3, width_ratios=[1.25, 1.05, 0.85], left=0.045, right=0.985,
                                   top=0.775, bottom=0.17, wspace=0.13)
        ax_perfil = fig.add_subplot(rejilla[0])
        ax_inicio = fig.add_subplot(rejilla[1])
        ax_fin = fig.add_subplot(rejilla[2])

        assert orden[0] == 1, 'se esperaba que autos fuera la clase con más entradas'
        segunda = orden[1]
        panel_perfil(ax_perfil, perfiles[1], cambios, perfiles[segunda], nombres[segunda])
        # Espacio para los nombres de las clases en el panel de inicio
        pos = ax_inicio.get_position()
        ax_inicio.set_position([pos.x0 + 0.085, pos.y0, pos.width - 0.085, pos.height])
        panel_cambios(ax_inicio, cambios, 'Inicio Peak', (-60, 340), '②  Al iniciar la tarifa alta',
                      'L–V 04→05 h · fin de semana 08→09 h', True)
        panel_cambios(ax_fin, cambios, 'Fin Peak', (-22, 16), '③  Al terminar la tarifa alta',
                      '20→21 h, ambos tipos de día', False)

        fig.text(0.045, 0.94,
                 f'Solo {aciertos} de {total} cambios en las fronteras de tarifa van en la dirección que predice el precio',
                 fontsize=20, fontweight='bold', color=TINTA)
        fig.text(0.045, 0.895,
                 'Modelo pigouviano, lo demás constante: al subir el peaje (inicio de Peak) deberían entrar menos vehículos, '
                 'y más al bajar (fin de Peak).',
                 fontsize=12, color=TINTA)
        fig.text(0.045, 0.862,
                 'Entre semana, las seis clases suben al iniciar Peak. Las coincidencias (✓) aparecen en camiones '
                 'en fin de semana y en autos al terminar Peak.',
                 fontsize=12, color=TINTA)

        leyenda = [
            Line2D([], [], color=COLOR['Lunes a viernes'], lw=2.4, marker='o', ms=7, label='Lunes a viernes (490 días)'),
            Line2D([], [], color=COLOR['Fin de semana'], lw=2.4, ls=(0, (5, 2.5)), marker='o', ms=7,
                   label='Fin de semana (194 días)'),
            Line2D([], [], color='#a3adb8', lw=1.8, label=f'{nombres[segunda]} en ①, mismos estilos de línea'),
            Patch(facecolor=PEAK_AMBOS, edgecolor='none', label='Tarifa alta (Peak)'),
            Patch(facecolor=ZONA, edgecolor='none', label='Dirección que predice el precio'),
        ]
        fig.legend(handles=leyenda, loc='lower left', bbox_to_anchor=(0.04, 0.045), ncol=5, frameon=False,
                   fontsize=10, handlelength=2.4, columnspacing=1.6)
        fig.text(0.045, 0.022,
                 '*Taxis y FHV: cargo por viaje igual en ambas franjas; se muestran como referencia y no cuentan en el total. '
                 f'Fuente: MTA, 684 días completos (5 ene 2025–21 nov 2026). Comparación descriptiva: no estima el efecto causal del peaje.',
                 fontsize=9, color=GRIS)

        FIGURAS.mkdir(parents=True, exist_ok=True)
        fig.savefig(FIGURAS / 'resumen_objetivo.svg', facecolor='white', metadata={'Date': None})
        fig.savefig(FIGURAS / 'resumen_objetivo.png', dpi=150, facecolor='white')
        ruta_svg = FIGURAS / 'resumen_objetivo.svg'
        ruta_svg.write_text('\n'.join(linea.rstrip() for linea in ruta_svg.read_text(encoding='utf-8').splitlines()) + '\n', encoding='utf-8')
        plt.close(fig)
    return aciertos, total


def main():
    perfiles, nombres, orden = cargar_perfiles()
    cambios = cargar_cambios()
    aciertos, total = generar(perfiles, nombres, orden, cambios)
    print(f'Cambios con el signo que predice el precio: {aciertos} de {total} (sin taxis/FHV).')
    print('Figura guardada en sitio/figuras/resumen_objetivo.svg y .png')


if __name__ == '__main__':
    main()
