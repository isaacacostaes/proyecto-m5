"""Vista general: seis paneles con todos los perfiles horarios del proyecto."""
import csv
import json
import math
from html import escape
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter

TIPOS = ('Lunes a viernes', 'Fin de semana')
COLORES = ('#096bce', '#b14616')
TINTA = '#172d43'


def cargar(raiz):
    with (raiz / 'analisis/resultados/perfil_horario_vehiculo.csv').open(encoding='utf-8-sig', newline='') as f:
        filas = list(csv.DictReader(f))
    assert len(filas) == 24 * 6 * 2
    datos = {}
    for clase in range(1, 7):
        datos[clase] = {}
        for tipo in TIPOS:
            grupo = sorted((f for f in filas if int(f['clase_id']) == clase and f['tipo_dia'] == tipo),
                           key=lambda f: int(f['hour_of_day']))
            assert [int(f['hour_of_day']) for f in grupo] == list(range(24))
            assert len({f['dias_observados'] for f in grupo}) == 1
            assert all(float(f['promedio_entradas']) >= 0 for f in grupo)
            datos[clase][tipo] = grupo
    return datos


def paso_vertical(maximo):
    base = 10 ** math.floor(math.log10(max(maximo / 4, .01)))
    return next(m * base for m in (1, 2, 2.5, 5, 10) if m * base * 4 >= maximo)


def generar(raiz, datos, movil=False):
    with plt.rc_context({'font.family': 'Arial', 'svg.fonttype': 'none', 'svg.hashsalt': 'resumen-perfiles-v1',
                         'text.color': TINTA, 'axes.labelcolor': TINTA,
                         'xtick.color': TINTA, 'ytick.color': TINTA}):
        fig, ejes = plt.subplots(6, 1, figsize=(7.2, 30)) if movil else plt.subplots(3, 2, figsize=(16, 16))
        if movil:
            fig.subplots_adjust(left=.23, right=.96, bottom=.09, top=.895, hspace=.72)
        else:
            fig.subplots_adjust(left=.095, right=.97, bottom=.17, top=.81, hspace=.54, wspace=.22)
        fig.text(.04, .976 if movil else .955,
                 'Todos los vehículos, todo el día' if movil else 'Las entradas cambian de ritmo según el vehículo y el tipo de día',
                 fontsize=23 if movil else 25, fontweight='bold')
        fig.text(.04, .956 if movil else .915,
                 'Promedios horarios · Suma de los doce cruces', fontsize=19 if movil else 20)
        dias = [int(datos[1][tipo][0]['dias_observados']) for tipo in TIPOS]
        leyenda = [Line2D([0], [0], color=c, linewidth=3, linestyle='-' if i == 0 else (0,(6,3))) for i,c in enumerate(COLORES)]
        fig.legend(leyenda, [f'Lunes a viernes ({dias[0]} días)', f'Fin de semana ({dias[1]} días)'],
                   loc='upper left', bbox_to_anchor=(.025, .943 if movil else .895),
                   ncol=1 if movil else 2, frameon=False, fontsize=20 if movil else 19)
        fig.text(.04, .902 if movil else .85,
                 'Peak: inicio 05 L–V / 09 fin de semana; fin 21.', fontsize=19 if movil else 18)
        for ax, clase in zip(ejes.flat, range(1,7)):
            nombre = datos[clase][TIPOS[0]][0]['vehiculo']
            mayor = max(float(f['promedio_entradas']) for tipo in TIPOS for f in datos[clase][tipo])
            paso = paso_vertical(mayor)
            ax.set(xlim=(0,24), ylim=(0,4*paso))
            ax.set_yticks([i*paso for i in range(5)])
            ax.yaxis.set_major_formatter(FuncFormatter(lambda v, pos: f'{v:,.0f}'))
            ax.set_xticks([0,5,9,12,18,21,24] if not movil else [0,5,9,15,21,24])
            ax.xaxis.set_major_formatter(FuncFormatter(lambda v, pos: f'{int(v):02d}'))
            ax.tick_params(axis='both', length=0, pad=7, labelsize=19 if movil else 16)
            ax.set_title(nombre, loc='left', fontsize=22 if movil else 20, fontweight='bold', pad=12)
            ax.set_ylabel('Entradas/h', fontsize=20 if movil else 17, labelpad=8)
            ax.set_xlabel('Hora local de Nueva York', fontsize=20 if movil else 17, labelpad=9)
            for lado in ax.spines.values():
                lado.set_visible(False)
            ax.grid(axis='y', color='#e1e7ed', linewidth=.7)
            ax.set_axisbelow(True)
            for hora, color in [(5,COLORES[0]),(9,COLORES[1]),(21,'#526275')]:
                ax.axvline(hora, color=color, linestyle=(0,(3,4)), alpha=.6, linewidth=1)
            for i,(tipo,color) in enumerate(zip(TIPOS,COLORES)):
                ax.plot([h+.5 for h in range(24)], [float(f['promedio_entradas']) for f in datos[clase][tipo]],
                        color=color, linewidth=2.8, linestyle='-' if i == 0 else (0,(6,3)))
        if movil:
            notas = ['Cada panel usa su propia escala vertical, desde cero.',
                     'Compara formas; consulta el eje para comparar niveles.',
                     'Cada fecha pesa lo mismo. Se excluyen dos días de 23 h.',
                     'Fuente: CSV MTA del proyecto, ene 2025–nov 2026.',
                     'Los perfiles no identifican el efecto causal del peaje.']
            for j,texto in enumerate(notas):
                fig.text(.04,.045-j*.0084,texto,fontsize=18)
        else:
            notas = ['Cada panel tiene su propia escala vertical, desde cero: compara las formas y consulta los ejes para comparar niveles.',
                     'Las marcas de 05 y 09 corresponden al inicio de Peak de cada tipo de día; 21 marca su fin en ambos.',
                     'Cada punto representa [h,h+1) y se ubica en h+0.5. Cada fecha pesa lo mismo; se excluyen dos días de 23 horas.',
                     'Fuente: CSV MTA del proyecto, 05 ene 2025–21 nov 2026. Los perfiles no identifican el efecto causal del peaje.']
            for j,texto in enumerate(notas):
                fig.text(.04,.085-j*.02,texto,fontsize=16)
        sufijo = '_movil' if movil else ''
        ruta = raiz / f'sitio/figuras/resumen_perfiles_vehiculos{sufijo}.svg'
        fig.savefig(ruta, metadata={'Date':None,'Creator':'grafica_resumen.py'})
        ruta.write_text('\n'.join(l.rstrip() for l in ruta.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8')
        if not movil:
            fig.savefig(raiz / 'sitio/figuras/resumen_perfiles_vehiculos.png', dpi=150)
        plt.close(fig)


def integrar_resumen(pagina, raiz):
    datos = cargar(raiz)
    generar(raiz, datos)
    generar(raiz, datos, movil=True)
    bloque = '''<section id="resumen-general"><div class="etiqueta">Panorama general · Las seis clases</div>
<h2>Todos los vehículos, todo el día</h2>
<p class="intro">Esta figura reúne las seis clases y las 24 horas. En cada panel, azul compara lunes a viernes y naranja el fin de semana, sumando los doce cruces. Las marcas verticales sitúan los cambios de tarifa. Primero observa cuándo aumenta o disminuye el flujo; después consulta los porcentajes de las comparaciones siguientes.</p>
<figure class="resumen-general"><picture><source media="(max-width:700px)" srcset="figuras/resumen_perfiles_vehiculos_movil.svg"><img src="figuras/resumen_perfiles_vehiculos.svg" width="1600" height="1600" alt="Resumen de seis perfiles: autos, camiones de una unidad, camiones articulados, autobuses, motocicletas y taxis/FHV. Cada panel muestra entradas promedio por hora entre semana y fin de semana, con marcas a las 05, 09 y 21 horas. Escala vertical propia por vehículo; todas comienzan en cero."></picture>
<figcaption>Los perfiles permiten comparar el ritmo diario de las seis clases y situar los cambios alrededor de Peak. Cada panel usa una escala vertical propia: una curva más alta en la imagen no implica más entradas que otra clase. Consulta las unidades y los valores del eje.</figcaption></figure>
<p class="aviso"><strong>Relación con el peaje:</strong> el impuesto pigouviano busca incorporar a la decisión privada las demoras que un viaje impone a terceros. Esta figura muestra entradas y horarios; no mide esas demoras ni separa el incentivo del peaje de los cambios habituales de demanda.</p>
<p><a href="figuras/resumen_perfiles_vehiculos.png" download>Descargar el resumen (PNG)</a> · <a href="figuras/resumen_perfiles_vehiculos.svg" download>Descargar versión vectorial (SVG)</a> · <a href="datos/perfil_horario_vehiculo.csv" download>Descargar todos los valores (CSV)</a></p></section>'''
    marca = '<section id="comparacion-vehiculos">'
    assert pagina.count(marca) == 1
    pagina = pagina.replace(marca,bloque+marca,1)
    pagina = pagina.replace('<a href="#comparacion-vehiculos">Comparar vehículos</a>',
                            '<a href="#resumen-general">Panorama general</a><a href="#comparacion-vehiculos">Cambios por vehículo</a>',1)
    pagina = pagina.replace('</style>', '''.resumen-general{background:white;border:1px solid var(--borde);border-radius:16px;overflow:hidden;margin:1.5rem 0}.resumen-general picture,.resumen-general img{display:block;width:100%;height:auto;min-width:0}.resumen-general figcaption{padding:1rem 1.5rem}\n</style>''',1)
    nota = ['RESUMEN GENERAL DE PERFILES',
            'Figura de seis paneles, con las 24 horas y dos tipos de dia. Suma de los doce cruces.',
            'Se muestran exactamente los 288 promedios de perfil_horario_vehiculo.csv.',
            'Cada clase tiene su propia escala vertical, desde cero; solo la forma es directamente comparable entre paneles.',
            'Marcas: inicio Peak a 05 L-V o 09 fin de semana; fin a 21 en ambos.',
            'Cada punto representa [h,h+1) y se coloca en h+0.5.',
            'No se cambia la muestra, la ponderacion ni la metrica. No hay suavizado ni aleatoriedad.',
            'La vista movil conserva los seis paneles en una columna.',
            'Conserva las comparaciones porcentuales y los perfiles individuales como detalle.',
            'El perfil horario no mide demoras ni identifica causalidad o peaje optimo.',
            'Reproduccion: python analisis/reproducir_perfiles.py']
    (raiz/'analisis/resultados/nota_resumen_general.txt').write_text('\n'.join(nota)+'\n',encoding='utf-8')
    return pagina
