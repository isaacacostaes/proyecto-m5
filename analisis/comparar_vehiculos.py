"""Compara las seis clases en las fronteras de Peak, sin cambiar la metrica."""
import csv
import shutil
from html import escape
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

TIPOS = ('Lunes a viernes', 'Fin de semana')
FRONTERAS = ('Inicio Peak', 'Fin Peak')
COLORES = ('#096bce', '#a44213')
TINTA = '#172d43'
ETIQUETAS = ['Autos, pickups\ny vans', 'Camiones de\nuna unidad', 'Camiones\narticulados',
             'Autobuses', 'Motocicletas', 'Taxis y FHV*']


def leer(raiz, nombre):
    with (raiz / 'analisis/resultados' / nombre).open(encoding='utf-8-sig', newline='') as archivo:
        return list(csv.DictReader(archivo))


def pct(valor):
    return f'{float(valor):+.2f}%'.replace('-', '−')


def validar_comparaciones(raiz):
    una = leer(raiz, 'cambios_por_vehiculo.csv')
    dos = leer(raiz, 'sensibilidad_dos_horas.csv')
    perfiles = {(f['tipo_dia'], int(f['clase_id']), int(f['hour_of_day'])): float(f['promedio_entradas'])
                for f in leer(raiz, 'perfil_horario_vehiculo.csv')}
    assert len(una) == len(dos) == 24
    for filas, ventana in [(una, 1), (dos, 2)]:
        for f in filas:
            hora, clase = int(f['hora_cambio']), int(f['clase_id'])
            antes = sum(perfiles[(f['tipo_dia'], clase, h)] for h in range(hora - ventana, hora)) / ventana
            despues = sum(perfiles[(f['tipo_dia'], clase, h)] for h in range(hora, hora + ventana)) / ventana
            assert int(f['ventana_horas']) == ventana
            assert abs(antes - float(f['antes_entradas_por_hora'])) < 1e-6
            assert abs(despues - float(f['despues_entradas_por_hora'])) < 1e-6
            assert abs(100 * (despues / antes - 1) - float(f['variacion_pct'])) < 1e-6
    return una, dos


def dibujar(raiz, tipo, filas, indice, movil=False):
    """Columnas con escalas propias, repetidas sin cambios entre tipos de dia."""
    tam = 21 if movil else 16
    with plt.rc_context({'font.family': 'Arial', 'svg.fonttype': 'none', 'svg.hashsalt': 'comparar-vehiculos-v1',
                         'text.color': TINTA, 'axes.labelcolor': TINTA, 'xtick.color': TINTA, 'ytick.color': TINTA}):
        fig, ejes = plt.subplots(2, 1, figsize=(7.2, 18)) if movil else plt.subplots(1, 2, figsize=(13.8, 9.2), sharey=True)
        if movil:
            fig.subplots_adjust(left=.39, right=.97, top=.78, bottom=.19, hspace=.7)
        else:
            fig.subplots_adjust(left=.245, right=.975, top=.68, bottom=.32, wspace=.21)
        n = {int(f['dias_pareados']) for f in filas}
        assert len(n) == 1 and len(filas) == 12
        fig.text(.04, .96 if movil else .94, tipo, fontsize=27 if movil else 25, fontweight='bold')
        fig.text(.04, .922 if movil else .875, f'{next(iter(n))} días completos · Ventanas de una hora', fontsize=21 if movil else 19)
        fig.text(.04, .886 if movil else .82, 'Cambio porcentual de entradas por hora', fontsize=21 if movil else 19)
        for i, (ax, frontera, color) in enumerate(zip(ejes, FRONTERAS, COLORES)):
            hora = 5 if tipo == TIPOS[0] else 9
            titulo = f'Inicio Peak · {hora:02d}:00\nComienza la franja alta' if i == 0 else 'Fin Peak · 21:00\nComienza la franja baja'
            ax.set_title(titulo, loc='left', fontsize=23 if movil else 19, fontweight='bold', pad=20)
            ax.set_ylim(5.6, -.6)
            ax.set_yticks(range(6), ETIQUETAS)
            ax.tick_params(axis='both', length=0, labelsize=tam, pad=10)
            if not movil and i == 1:
                ax.tick_params(axis='y', labelleft=False)
            ax.set_xlim((-60, 460) if i == 0 else (-22, 15))
            ax.set_xticks([-50, 0, 100, 200, 300] if i == 0 else [-20, -10, 0, 10])
            ax.set_xlabel('Cambio (%)', fontsize=22 if movil else 17, labelpad=13)
            ax.axvline(0, color='#526275', linewidth=1.2, linestyle=(0, (3, 4)))
            for lado in ax.spines.values():
                lado.set_visible(False)
            ax.grid(axis='y', color='#e4e9ee', linewidth=.7)
            ax.set_axisbelow(True)
            for clase in range(1, 7):
                f = next(f for f in filas if int(f['clase_id']) == clase and f['cambio'] == frontera)
                valor = float(f['variacion_pct'])
                ax.plot(valor, clase - 1, marker='o', markersize=8,
                        markerfacecolor='white' if clase == 6 else color,
                        markeredgecolor='#526275' if clase == 6 else color, markeredgewidth=1.6)
                ax.annotate(pct(valor), (valor, clase - 1), xytext=(9, 0), textcoords='offset points',
                            va='center', fontsize=21 if movil else 16, fontweight='bold',
                            color='#526275' if clase == 6 else color,
                            bbox=dict(facecolor='white', edgecolor='none', pad=.3))
        if movil:
            notas = ['Cero: sin cambio. A la izquierda: menos entradas.',
                     'Cada columna tiene su propia escala.',
                     '*Taxis/FHV inscritos: cargo por viaje constante.',
                     'Cambios observados; no son efectos causales.']
            for j, texto in enumerate(notas):
                fig.text(.04, .089 - j * .021, texto, fontsize=21)
        else:
            fig.text(.04, .15, 'Cero: sin cambio. Izquierda: menos entradas; derecha: más. Escalas distintas por columna, iguales entre tipos de día.', fontsize=15)
            fig.text(.04, .096, '*Taxis/FHV inscritos: cargo por viaje constante entre franjas. Su variación horaria se muestra como contexto.', fontsize=15)
            fig.text(.04, .043, 'Fuente: CSV del proyecto, MTA. Misma muestra por comparación. No se identifica causalidad ni elasticidad.', fontsize=15)
        sufijo = '_movil' if movil else ''
        ruta = raiz / f'sitio/figuras/comparacion_vehiculos_{indice}{sufijo}.svg'
        fig.savefig(ruta, metadata={'Date': None, 'Creator': 'comparar_vehiculos.py'})
        ruta.write_text('\n'.join(l.rstrip() for l in ruta.read_text(encoding='utf-8').splitlines()) + '\n', encoding='utf-8')
        if not movil:
            fig.savefig(raiz / f'sitio/figuras/comparacion_vehiculos_{indice}.png', dpi=160)
        plt.close(fig)


def integrar_comparacion_vehiculos(pagina, raiz):
    una, dos = validar_comparaciones(raiz)
    figuras, resumen, filas_csv = [], [], []
    indice_dos = {(f['tipo_dia'], f['clase_id'], f['cambio']): f for f in dos}
    for indice, tipo in enumerate(TIPOS):
        filas = [f for f in una if f['tipo_dia'] == tipo]
        dibujar(raiz, tipo, filas, indice)
        dibujar(raiz, tipo, filas, indice, movil=True)
        inicio = [f for f in filas if f['cambio'] == 'Inicio Peak']
        suben = sum(float(f['variacion_pct']) > 0 for f in inicio)
        bajan = [f['vehiculo'].lower() for f in inicio if float(f['variacion_pct']) < 0]
        texto = (f'{tipo}: al iniciar Peak aumentan {suben} de las {len(inicio)} clases.'
                 + (f' Disminuyen {" y ".join(bajan)}.' if bajan else ''))
        resumen.append(texto)
        figuras.append(f'''<figure class="comparacion-clases"><picture><source media="(max-width:700px)" srcset="figuras/comparacion_vehiculos_{indice}_movil.svg"><img src="figuras/comparacion_vehiculos_{indice}.svg" width="1380" height="920" alt="{escape(texto)} Los cambios de inicio y fin aparecen por separado; niveles y ventanas en las tablas siguientes."></picture><figcaption>{escape(texto)} Los puntos a la izquierda de cero indican menos entradas; a la derecha, más. Cada columna conserva su escala entre ambos tipos de día.</figcaption></figure>''')
        for f in sorted(filas, key=lambda f: (int(f['clase_id']), int(f['hora_cambio']))):
            g = indice_dos[(tipo, f['clase_id'], f['cambio'])]
            filas_csv.append(dict(tipo_dia=tipo, clase_id=f['clase_id'], vehiculo=f['vehiculo'], cambio=f['cambio'],
                                  hora_cambio=f['hora_cambio'], dias_pareados=f['dias_pareados'],
                                  antes_entradas_por_hora=f['antes_entradas_por_hora'],
                                  despues_entradas_por_hora=f['despues_entradas_por_hora'],
                                  diferencia_entradas_por_hora=f['diferencia_entradas_por_hora'],
                                  variacion_una_hora_pct=f['variacion_pct'], variacion_dos_horas_pct=g['variacion_pct']))
    nombre = 'comparacion_visual_vehiculos.csv'
    with (raiz / 'analisis/resultados' / nombre).open('w', encoding='utf-8', newline='') as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas_csv[0]))
        escritor.writeheader()
        escritor.writerows(filas_csv)
    shutil.copyfile(raiz / 'analisis/resultados' / nombre, raiz / 'sitio/datos' / nombre)
    bloque = f'''<section id="comparacion-vehiculos"><div class="etiqueta">Comparación principal · Las seis clases</div>
<h2>Los cambios de entradas difieren entre vehículos</h2>
<p class="intro">Cada punto compara la hora anterior y posterior al inicio o fin de Peak, sumando los doce cruces. Las filas permiten comparar las seis clases sin superponer sus perfiles. Las columnas tienen escalas distintas porque los aumentos de la mañana son mucho mayores; cada columna usa la misma escala entre semana y fin de semana.</p>
{''.join(figuras)}
<p class="aviso"><strong>Cómo leer esta comparación:</strong> un cambio porcentual grande puede partir de pocas entradas. Consulta también los niveles y diferencias absolutas del desplegable <a href="#perfiles">«Comparar niveles y cambios de las seis clases»</a>. La sensibilidad a dos horas está en <a href="#sensibilidad">«Sensibilidad»</a>. Estos porcentajes describen el flujo; no miden elasticidades ni el daño externo de cada clase.</p>
<p>Las diferencias pueden ser compatibles con distintas posibilidades de cambiar el horario, pero también con rutinas de trabajo, reparto y ocio, composición de rutas y regímenes de cobro. Los taxis/FHV inscritos tienen un cargo por viaje constante entre franjas; sus puntos huecos aportan contexto y no constituyen un control causal. Los grupos agregados también pueden incluir vehículos exentos.</p>
<p><a href="figuras/comparacion_vehiculos_0.png" download>Descargar comparación entre semana (PNG)</a> · <a href="figuras/comparacion_vehiculos_1.png" download>Descargar comparación de fin de semana (PNG)</a> · <a href="datos/{nombre}" download>Descargar niveles, cambios y sensibilidad (CSV)</a></p></section>'''
    assert pagina.count('<section id="hallazgo">') == 1
    pagina = pagina.replace('<section id="hallazgo">', bloque + '<section id="hallazgo">', 1)
    pagina = pagina.replace('Hallazgo principal · Autos, pickups y vans', 'Contexto horario · Autos, pickups y vans', 1)
    pagina = pagina.replace('<a href="#hallazgo">Hallazgo principal</a>', '<a href="#comparacion-vehiculos">Comparar vehículos</a><a href="#hallazgo">Contexto horario</a>', 1)
    puente = '''<div id="externalidad-peaje" class="puente-economico">
<article class="tarjeta"><h3>1. Costo privado</h3><p>Quien decide viajar considera el beneficio del viaje frente a su propio tiempo, combustible y peaje.</p></article>
<article class="tarjeta"><h3>2. Externalidad negativa</h3><p>Un vehículo adicional puede retrasar a otros viajeros. Ese tiempo impuesto a terceros es un costo externo que quien entra no incorpora por completo. El costo marginal social suma el costo privado y ese daño marginal externo.</p></article>
<article class="tarjeta"><h3>3. Impuesto pigouviano</h3><p>El peaje busca incorporar ese daño a la decisión privada. En el modelo ideal, t* = D′(Q*): se cobra el daño marginal externo en el óptimo social. La finalidad es alinear decisiones y costos sociales, sin suponer que la tarifa observada sea óptima.</p></article></div>
<p class="aviso"><strong>Conexión con las gráficas:</strong> comparar vehículos permite observar diferencias de flujo alrededor de las franjas, pero no ordenar cuánto daño externo causa cada clase. Para hacerlo faltan velocidades, tiempos de viaje, ocupación y costos externos. Un aumento de entradas al iniciar Peak tampoco refuta por sí solo el modelo: la demanda de viajes cambia con la hora.</p>'''
    marca = '<p class="intro">La predicción del incentivo del precio'
    assert pagina.count(marca) == 1
    pagina = pagina.replace(marca, puente + marca, 1)
    pagina = pagina.replace('</style>', '''.comparacion-clases{margin:1.5rem 0;border:1px solid var(--borde);border-radius:16px;overflow:hidden;background:white}.comparacion-clases picture,.comparacion-clases img{display:block;width:100%;height:auto;min-width:0}.comparacion-clases figcaption{padding:1rem 1.5rem}.puente-economico{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1rem;margin:1.5rem 0}@media(max-width:850px){.puente-economico{grid-template-columns:1fr}}\n</style>''', 1)
    nota = ['COMPARACION VISUAL DE VEHICULOS Y PUENTE CON EXTERNALIDADES',
            'Fuente: cambios_por_vehiculo.csv y sensibilidad_dos_horas.csv.',
            'Se conservan muestra, ponderacion, fronteras y metricas de la especificacion.',
            '24 cambios de una hora dibujados; 24 cambios de dos horas en el CSV descargable.',
            'Los 48 cambios se comprueban contra los perfiles horarios de las seis clases.',
            'Escala inicio: -60 a 460%; escala fin: -22 a 15%. Iguales entre tipos de dia.',
            'Las escalas por columna difieren expresamente. No son elasticidades ni efectos causales.',
            'Puntos huecos: taxis/FHV, cuyo regimen inscrito no cambia entre franjas.',
            *resumen, '', 'PUENTE ECONOMICO',
            'Costo privado + dano marginal externo = costo marginal social.',
            'Impuesto ideal t*=D\'(Q*) bajo los supuestos del modelo del curso.',
            'Entradas no miden retrasos ni dano externo por clase. No se estima el peaje optimo.',
            'Las conclusiones personales siguen reservadas al estudiante.',
            '', 'Reproduccion: python analisis/reproducir_perfiles.py']
    (raiz / 'analisis/resultados/nota_comparacion_vehiculos.txt').write_text('\n'.join(nota) + '\n', encoding='utf-8')
    return pagina
