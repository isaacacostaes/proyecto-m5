"""Una figura principal de autos: contexto horario, fronteras y sensibilidad.

Reutiliza los resultados de la especificacion; no introduce estimacion causal.
Genera SVG y PNG para el sitio y para una presentacion.
"""
import csv
import json
import shutil
from html import escape
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

TIPOS = ('Lunes a viernes', 'Fin de semana')
AZUL = '#0039a6'
NARANJA = '#a44213'
GRIS = '#6c7783'
TINTA = '#172d43'
FUENTES = {
    'libro': 'https://cup.columbia.edu/book/better-data-visualizations/9780231550154/',
    'autor': 'https://policyviz.com/2021/02/11/inside-better-data-visualizations-a-guide-for-scholars-researchers-and-wonks/',
    'economist': 'https://medium.com/the-economist/mistakes-weve-drawn-a-few-8cdd8a42d368',
}


def leer(raiz, nombre):
    with (raiz / 'analisis/resultados' / nombre).open(encoding='utf-8-sig', newline='') as archivo:
        return list(csv.DictReader(archivo))


def porcentaje(valor):
    return f'{float(valor):+.2f}%'.replace('-', '−')


def cargar(raiz):
    perfiles = [f for f in leer(raiz, 'perfil_horario_vehiculo.csv') if f['clase_id'] == '1']
    cambios = [f for f in leer(raiz, 'cambios_por_vehiculo.csv') if f['clase_id'] == '1']
    sensibilidad = [f for f in leer(raiz, 'sensibilidad_dos_horas.csv') if f['clase_id'] == '1']
    resultado = []
    for tipo in TIPOS:
        filas = sorted((f for f in perfiles if f['tipo_dia'] == tipo), key=lambda f: int(f['hour_of_day']))
        assert [int(f['hour_of_day']) for f in filas] == list(range(24))
        assert len({f['dias_observados'] for f in filas}) == 1
        valores = [float(f['promedio_entradas']) for f in filas]
        inicio = 5 if tipo == TIPOS[0] else 9
        comparaciones = {}
        for frontera, hora in [('Inicio Peak', inicio), ('Fin Peak', 21)]:
            for ventana, registros in [(1, cambios), (2, sensibilidad)]:
                fila = next(f for f in registros if f['tipo_dia'] == tipo and f['cambio'] == frontera)
                antes = sum(valores[hora - ventana:hora]) / ventana
                despues = sum(valores[hora:hora + ventana]) / ventana
                assert abs(antes - float(fila['antes_entradas_por_hora'])) < 1e-6
                assert abs(despues - float(fila['despues_entradas_por_hora'])) < 1e-6
                assert abs(100 * (despues / antes - 1) - float(fila['variacion_pct'])) < 1e-6
                comparaciones[(frontera, ventana)] = fila
        resultado.append(dict(tipo=tipo, valores=valores, inicio=inicio,
                              dias=int(filas[0]['dias_observados']), comparaciones=comparaciones))
    return resultado


def panel(ax, grupo, movil=False):
    """Misma escala para ambos tipos de dia; puntos en el centro de cada hora."""
    valores = [v / 1000 for v in grupo['valores']]
    tam = 14 if movil else 17
    ax.axvspan(grupo['inicio'], 21, color='#edf2f6', zorder=0)
    ax.plot([h + .5 for h in range(24)], valores, color=GRIS, linewidth=2.5, zorder=2)
    ax.set(xlim=(0, 24), ylim=(0, 24))
    ax.set_yticks([0, 5, 10, 15, 20])
    ax.set_xticks([0, 6, 12, 18, 24] if movil else [0, 5, 9, 12, 18, 21, 24])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, pos: f'{int(v):02d}'))
    ax.tick_params(axis='both', which='both', length=0, pad=8, labelsize=tam)
    for espina in ax.spines.values():
        espina.set_visible(False)
    ax.grid(axis='y', color='#dce3e8', linewidth=.7)
    ax.set_axisbelow(True)
    ax.set_xlabel('Hora local de Nueva York', fontsize=tam, labelpad=13, color=TINTA)
    ax.set_ylabel('Miles de entradas por hora', fontsize=tam, labelpad=10, color=TINTA)
    ax.set_title(f'{grupo["tipo"]}\n{grupo["dias"]} días completos', loc='left',
                 fontsize=17 if movil else 21, fontweight='bold', color=TINTA, pad=26)
    ax.text((grupo['inicio'] + 21) / 2, 23.1, 'Tarifa alta · Peak', ha='center',
            fontsize=12 if movil else 16, color='#526275')
    for frontera, hora, color in [('Inicio Peak', grupo['inicio'], AZUL), ('Fin Peak', 21, NARANJA)]:
        ax.axvline(hora, color='#9aa8b5', linewidth=1, linestyle=(0, (3, 4)), zorder=1)
        ax.plot([hora - .5, hora + .5], [valores[hora - 1], valores[hora]],
                color=color, linewidth=3, marker='o', markersize=5, zorder=4)
        cambio = grupo['comparaciones'][(frontera, 1)]['variacion_pct']
        texto = f'{hora:02d}:00\n{porcentaje(cambio)}' if movil else f'{hora:02d}:00 · {porcentaje(cambio)}'
        posicion = (.4 if movil else 4, 21.5) if frontera == 'Inicio Peak' else (23.7, 16.8)
        ax.annotate(texto, xy=(hora + .5, valores[hora]), xytext=posicion,
                    fontsize=14 if movil else 18, color=color, fontweight='bold',
                    ha='left' if frontera == 'Inicio Peak' else 'right', va='top',
                    arrowprops=dict(arrowstyle='-', color=color, linewidth=1.2),
                    bbox=dict(facecolor='white', edgecolor='none', alpha=.92, pad=2), zorder=5)


def generar_figuras(raiz):
    grupos = cargar(raiz)
    carpeta = raiz / 'sitio/figuras'
    plt.rcParams.update({'font.family': 'Arial', 'svg.fonttype': 'none',
                         'axes.labelcolor': TINTA, 'xtick.color': TINTA, 'ytick.color': TINTA,
                         'text.color': TINTA, 'svg.hashsalt': 'congestion-explicativa-v1'})
    metadatos = {'Date': None, 'Creator': 'Proyecto de congestion: grafica_explicativa.py'}
    for i, grupo in enumerate(grupos):
        for movil in [False, True]:
            fig, ax = plt.subplots(figsize=(4.6, 5.8) if movil else (8.2, 6.6))
            fig.subplots_adjust(left=.17 if movil else .13, right=.97, bottom=.28, top=.77)
            panel(ax, grupo, movil)
            una = porcentaje(grupo['comparaciones'][('Fin Peak', 1)]['variacion_pct'])
            dos = porcentaje(grupo['comparaciones'][('Fin Peak', 2)]['variacion_pct'])
            fig.text(.07, .115, f'A las 21:00: {una} con una hora.', fontsize=14 if movil else 17)
            fig.text(.07, .065, f'Con dos horas: {dos}.', fontsize=14 if movil else 17, fontweight='bold')
            sufijo = '_movil' if movil else ''
            fig.savefig(carpeta / f'lectura_autos_{i}{sufijo}.svg', metadata=metadatos)
            plt.close(fig)

    fig, ejes = plt.subplots(1, 2, figsize=(16, 10))
    fig.subplots_adjust(left=.07, right=.97, bottom=.31, top=.70, wspace=.25)
    fig.text(.055, .95, 'Las entradas suben al iniciar Peak;', fontsize=27, fontweight='bold')
    fig.text(.055, .90, 'el repunte nocturno depende de la ventana', fontsize=27, fontweight='bold')
    fig.text(.055, .845, 'Autos, pickups y vans · Promedios horarios · Suma de los doce cruces', fontsize=20)
    for ax, grupo in zip(ejes, grupos):
        panel(ax, grupo)
    fig.text(.055, .20, 'Al terminar Peak, el aumento inmediato cambia a una disminución con ventanas de dos horas:', fontsize=17)
    fig.text(.055, .16, '   '.join(f'{g["tipo"]}: {porcentaje(g["comparaciones"][("Fin Peak", 2)]["variacion_pct"])}' for g in grupos), fontsize=18, fontweight='bold')
    fig.text(.055, .10, 'Cada punto representa una hora; se ubica en el centro de su intervalo. Los porcentajes comparan las horas contiguas.', fontsize=15)
    fig.text(.055, .065, 'Fuente: CSV locales MTA, 05 ene 2025–21 nov 2026. Mismos días en cada comparación; se excluyen dos días de 23 horas.', fontsize=15)
    fig.text(.055, .03, 'Asociaciones descriptivas: la demanda también cambia con la hora. No se identifica el efecto causal ni el peaje óptimo.', fontsize=15)
    fig.savefig(carpeta / 'lectura_economica_autos.svg', metadata=metadatos)
    fig.savefig(carpeta / 'lectura_economica_autos.png', dpi=160, metadata={'Software': metadatos['Creator']})
    plt.close(fig)
    # Matplotlib deja espacios al final de algunas lineas del SVG.
    for ruta in carpeta.glob('lectura_*.svg'):
        texto = ruta.read_text(encoding='utf-8')
        ruta.write_text('\n'.join(linea.rstrip() for linea in texto.splitlines()) + '\n', encoding='utf-8')
    return grupos


def insertar_grafica(pagina, raiz):
    grupos = generar_figuras(raiz)
    imagenes = []
    filas = []
    for i, grupo in enumerate(grupos):
        comp = grupo['comparaciones']
        alt = (f'{grupo["tipo"]}: al iniciar Peak el cambio inmediato es '
               f'{porcentaje(comp[("Inicio Peak", 1)]["variacion_pct"])}. Al terminar, '
               f'{porcentaje(comp[("Fin Peak", 1)]["variacion_pct"])} con una hora y '
               f'{porcentaje(comp[("Fin Peak", 2)]["variacion_pct"])} con dos horas.')
        imagenes.append(f'<picture><source media="(max-width:700px)" srcset="figuras/lectura_autos_{i}_movil.svg">'
                        f'<img src="figuras/lectura_autos_{i}.svg" alt="{escape(alt)}" width="820" height="660"></picture>')
        for (frontera, ventana), f in comp.items():
            filas.append(dict(tipo_dia=grupo['tipo'], cambio=frontera, ventana_horas=ventana,
                              dias_pareados=grupo['dias'], antes_entradas_por_hora=f['antes_entradas_por_hora'],
                              despues_entradas_por_hora=f['despues_entradas_por_hora'], variacion_pct=f['variacion_pct']))
    nombre_csv = 'comparaciones_grafica_autos.csv'
    with (raiz / 'analisis/resultados' / nombre_csv).open('w', encoding='utf-8', newline='') as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)
    shutil.copyfile(raiz / 'analisis/resultados' / nombre_csv, raiz / 'sitio/datos' / nombre_csv)
    bloque = f'''
<section id="hallazgo">
<div class="etiqueta">Hallazgo principal · Autos, pickups y vans</div>
<h2>Las entradas suben al iniciar Peak; el repunte nocturno depende de la ventana</h2>
<p class="intro">El incentivo del precio, manteniendo lo demás constante, sugiere menos entradas cuando empieza la tarifa alta. En el promedio observado las entradas aumentan. La gráfica conserva el día completo para mostrar el contexto horario en el que ocurre ese aumento.</p>
<figure class="principal-explicativa"><div class="paneles-explicativos">{''.join(imagenes)}</div>
<figcaption>El fondo sombreado marca Peak. La línea gris muestra el perfil del día; los segmentos azules y naranjas destacan las horas contiguas al inicio y fin de Peak. Ambos paneles usan los mismos ejes, empezando en cero. Los puntos se ubican en el centro de cada intervalo horario.</figcaption></figure>
<p class="aviso"><strong>Lectura económica:</strong> la demanda de viajes también cambia con la hora. Estos perfiles no separan ese cambio del incentivo del peaje. Por la noche, la subida entre las horas que empiezan a las 20:00 y 21:00 se convierte en una caída al comparar 19:00–21:00 con 21:00–23:00. Es una señal de sensibilidad descriptiva, no una estimación del efecto del impuesto.</p>
<p class="pendiente">Fuente: los CSV de la MTA incluidos en el proyecto, del 5 de enero de 2025 al 21 de noviembre de 2026. Cada fecha pesa lo mismo; lunes a viernes incluye festivos. Se excluyen los dos días de 23 horas. Los cambios son porcentajes entre promedios de las mismas fechas, no el promedio de porcentajes diarios.</p>
<p><a href="figuras/lectura_economica_autos.png" download>Descargar la gráfica para presentar (PNG)</a> · <a href="figuras/lectura_economica_autos.svg" download>Descargar versión vectorial (SVG)</a> · <a href="datos/{nombre_csv}" download>Descargar las comparaciones (CSV)</a></p>
<details class="detalle"><summary>Cómo se eligió el diseño</summary>
<p>Se da prioridad a una pregunta y una clase de vehículos. Los dos paneles usan escalas comunes; los colores solo resaltan las fronteras que se comparan. Las anotaciones explican los datos sin obligar a consultar una leyenda separada. Las demás clases y cruces se mantienen como detalle para explorar.</p>
<p>Referencia: Jonathan Schwabish, <a href="{FUENTES['libro']}"><cite>Better Data Visualizations</cite> (2021)</a>, a través de su <a href="{FUENTES['autor']}">presentación pública del libro y sus principios</a>; y Sarah Leo, <a href="{FUENTES['economist']}"><cite>Mistakes, we’ve drawn a few</cite> (2019)</a>, autocrítica de The Economist sobre escalas, claridad y exceso de detalle.</p>
</details></section>
'''
    assert pagina.count('<section id="perfiles">') == 1
    pagina = pagina.replace('<section id="perfiles">', bloque + '<section id="perfiles">', 1)
    marca = '<div class="perfiles-grid">'
    inicio = pagina.index(marca, pagina.index('<section id="perfiles">'))
    fin = pagina.index('</div>\n<p>El máximo', inicio) + len('</div>')
    pagina = pagina[:inicio] + '<details class="detalle"><summary>Explorar los seis perfiles por vehículo</summary>' + pagina[inicio:fin] + '</details>' + pagina[fin:]
    pagina = pagina.replace('<a href="#perfiles">Perfiles por vehículo</a>', '<a href="#hallazgo">Hallazgo principal</a><a href="#perfiles">Otros perfiles</a>', 1)
    pagina = pagina.replace('</style>', '''.principal-explicativa{margin:1.5rem 0;background:white;border:1px solid var(--borde);border-radius:16px;overflow:hidden}.paneles-explicativos{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0}.paneles-explicativos picture{display:block;min-width:0}.paneles-explicativos img{display:block;width:100%;height:auto;min-width:0}.principal-explicativa figcaption{padding:1rem 1.5rem}@media(max-width:1050px){.paneles-explicativos{grid-template-columns:1fr}}\n</style>''', 1)
    nota = [
        'NOTA DE DISENO DE LA GRAFICA EXPLICATIVA',
        'Figura: lectura_economica_autos.svg y .png. Reproduccion: python analisis/reproducir_perfiles.py.',
        'El generador grafica_explicativa.py reutiliza las metricas de la especificacion.',
        'No se alteran muestra, datos, ventanas ni ponderacion por fecha.',
        'Cada punto representa [h,h+1) y se ubica en h+0.5. La sombra representa la franja Peak.',
        'La escala vertical y horizontal es igual para ambos tipos de dia y comienza en cero.',
        'Azul: comparacion de una hora al inicio; naranja: comparacion de una hora al fin.',
        'Los porcentajes se validan contra los perfiles y los CSV originales de resultados.',
        'La sensibilidad a dos horas se presenta junto al cambio nocturno inmediato.',
        'No se anaden intervalos de confianza ni interpretaciones causales.',
        '', 'REFERENCIAS CONSULTADAS',
        'Schwabish (2021): ficha editorial y presentacion publica del autor; no se consulto el texto integral del libro.',
        FUENTES['libro'], FUENTES['autor'],
        'Aplicacion: foco, contexto suficiente, pocos colores, anotaciones y dos paneles comparables.',
        'Sarah Leo (27/03/2019): Mistakes, we have drawn a few. The Economist en Medium.',
        FUENTES['economist'],
        'Aplicacion: escalas sin cortes, sin doble eje y sin acumular todo el detalle en la figura principal.',
        '', 'COMPARACIONES MOSTRADAS O DISPONIBLES EN EL CSV',
        *[json.dumps(f, ensure_ascii=False) for f in filas],
    ]
    (raiz / 'analisis/resultados/nota_diseno_grafica_explicativa.txt').write_text('\n'.join(nota) + '\n', encoding='utf-8')
    return pagina
