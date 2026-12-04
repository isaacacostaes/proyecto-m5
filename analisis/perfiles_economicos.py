"""Presenta perfiles y comparaciones descriptivas calculados por el analisis.

No estima causalidad ni redacta las conclusiones personales del estudiante.
Se utiliza desde construir_sitio_congestion.py; no requiere dependencias nuevas.
"""
import csv
import json
import math
import shutil
from collections import defaultdict
from html import escape

TIPOS = ('Lunes a viernes', 'Fin de semana')
COLORES = ('#096bce', '#b14616')


def leer(raiz, nombre):
    with (raiz / 'analisis/resultados' / nombre).open(encoding='utf-8-sig', newline='') as archivo:
        return list(csv.DictReader(archivo))


def nivel(valor):
    return f'{float(valor):,.2f}'


def cambio(valor):
    if valor == '':
        return 'Sin base'
    redondeado = round(float(valor), 2)
    return '0.00%' if redondeado == 0 else f'{redondeado:+.2f}%'


def tabla(encabezados, filas, titulo):
    cabecera = ''.join(f'<th scope="col">{escape(c)}</th>' for c in encabezados)
    cuerpo = []
    for fila in filas:
        celdas = f'<th scope="row">{escape(str(fila[0]))}</th>'
        celdas += ''.join(f'<td>{escape(str(c))}</td>' for c in fila[1:])
        cuerpo.append(f'<tr>{celdas}</tr>')
    return (f'<div class="tabla" role="region" aria-label="{escape(titulo)}; desplazamiento horizontal" tabindex="0">'
            f'<table><caption>{escape(titulo)}</caption><thead><tr>{cabecera}</tr></thead>'
            f'<tbody>{"".join(cuerpo)}</tbody></table></div>')


def perfil_svg(filas, titulo, archivo):
    """Dos series horarias; cada imagen informa su propia escala vertical."""
    grupos = [[f for f in filas if f['tipo_dia'] == tipo] for tipo in TIPOS]
    for grupo in grupos:
        grupo.sort(key=lambda f: int(f['hour_of_day']))
        assert [int(f['hour_of_day']) for f in grupo] == list(range(24))
    mayor = max(float(f['promedio_entradas']) for f in filas)
    paso_base = 10 ** math.floor(math.log10(max(mayor / 4, 1)))
    paso = math.ceil(mayor / 4 / paso_base) * paso_base
    techo = paso * 4
    x = lambda h: 100 + float(h) / 23 * 650
    y = lambda q: 355 - float(q) / techo * 205
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 500" role="img" aria-labelledby="titulo descripcion">',
           f'<title id="titulo">{escape(titulo)}: perfil horario de entradas</title>',
           '<desc id="descripcion">Entradas promedio por hora, con igual peso por fecha. Azul: lunes a viernes; naranja discontinua: fin de semana. Lineas verticales: inicio de Peak a las 05:00 y 09:00; fin a las 21:00. Valores descargables en CSV. Escala vertical propia.</desc>',
           '<rect width="800" height="500" fill="white"/>',
           '<g font-family="Arial,sans-serif" fill="#172d43">',
           f'<text x="25" y="38" font-size="28" font-weight="bold">{escape(titulo)}</text>',
           '<text x="25" y="71" font-size="24">Entradas promedio por hora · Escala propia</text>']
    for i, (color, tipo) in enumerate(zip(COLORES, TIPOS)):
        izq = 30 + i * 380
        estilo = ' stroke-dasharray="9 5"' if i else ''
        svg.append(f'<line x1="{izq}" x2="{izq + 34}" y1="105" y2="105" stroke="{color}" stroke-width="4"{estilo}/><text x="{izq + 44}" y="113" font-size="24">{tipo}</text>')
    for i in range(5):
        q = i * paso
        svg.append(f'<line x1="100" x2="750" y1="{y(q):.2f}" y2="{y(q):.2f}" stroke="#dce5ee"/><text x="88" y="{y(q) + 8:.2f}" text-anchor="end" font-size="23">{q:,.0f}</text>')
    for hora, color, texto in [(5, COLORES[0], '05 L–V'), (9, COLORES[1], '09 F/S'), (21, '#40546a', '21 Fin')]:
        svg.append(f'<line x1="{x(hora):.2f}" x2="{x(hora):.2f}" y1="145" y2="355" stroke="{color}" stroke-dasharray="5 5"/><text x="{x(hora):.2f}" y="140" text-anchor="middle" font-size="22" fill="{color}">{texto}</text>')
    for i, (grupo, color) in enumerate(zip(grupos, COLORES)):
        puntos = ' '.join(f'{x(f["hour_of_day"]):.2f},{y(f["promedio_entradas"]):.2f}' for f in grupo)
        estilo = ' stroke-dasharray="9 5"' if i else ''
        svg.append(f'<polyline points="{puntos}" fill="none" stroke="{color}" stroke-width="4"{estilo}/>')
        for f in grupo:
            etiqueta = f'{f["tipo_dia"]}, {int(f["hour_of_day"]):02d}:00: {nivel(f["promedio_entradas"])} entradas/h'
            svg.append(f'<circle cx="{x(f["hour_of_day"]):.2f}" cy="{y(f["promedio_entradas"]):.2f}" r="3.5" fill="{color}"><title>{escape(etiqueta)}</title></circle>')
    for hora in [0, 5, 9, 12, 18, 21, 23]:
        svg.append(f'<text x="{x(hora):.2f}" y="390" text-anchor="middle" font-size="24">{hora:02d}</text>')
    svg += ['<text x="425" y="432" text-anchor="middle" font-size="24">Hora local de Nueva York · Inicio del intervalo</text>',
            '<text x="25" y="476" font-size="22">Dias completos · Fuente: CSV del proyecto, MTA</text>', '</g></svg>']
    archivo.write_text('\n'.join(svg), encoding='utf-8')


def ficha_perfil(filas, titulo, nombre, sitio):
    perfil_svg(filas, titulo, sitio / 'figuras' / nombre)
    picos = []
    for tipo in TIPOS:
        grupo = [f for f in filas if f['tipo_dia'] == tipo]
        mayor = max(float(f['promedio_entradas']) for f in grupo)
        horas = [int(f['hour_of_day']) for f in grupo if float(f['promedio_entradas']) == mayor]
        intervalos = ', '.join(f'{h:02d}:00–{h + 1:02d}:00' for h in sorted(horas))
        picos.append(f'{tipo}: máximo en {intervalos} ({nivel(mayor)} entradas/h).')
    return (f'<figure class="grafica perfil"><div class="deslizar" role="region" tabindex="0" aria-label="Perfil de {escape(titulo)}; desplazamiento horizontal">'
            f'<img src="figuras/{nombre}" width="800" height="500" alt="{escape(titulo)}. {escape(" ".join(picos))}"></div>'
            f'<figcaption>{escape(" ".join(picos))}</figcaption></figure>')


def integrar_perfiles(pagina, raiz):
    sitio = raiz / 'sitio'
    perfiles = leer(raiz, 'perfil_horario_vehiculo.csv')
    conjunto = leer(raiz, 'perfil_horario_cruce_vehiculo.csv')
    vehiculos = leer(raiz, 'cambios_por_vehiculo.csv')
    dos_horas = leer(raiz, 'sensibilidad_dos_horas.csv')
    cruces = leer(raiz, 'cambios_autos_por_cruce.csv')
    anual = leer(raiz, 'sensibilidad_por_ano.csv')
    auditoria = json.loads((raiz / 'analisis/resultados/auditoria.json').read_text(encoding='utf-8'))
    catalogo = {int(f['clase_id']): f['vehiculo'] for f in vehiculos}
    catalogo_cruces = {int(f['cruce_id']): f['cruce'] for f in cruces}

    # Comprobacion de conservacion: la suma de cruces recupera cada perfil vehicular.
    sumas = defaultdict(float)
    for f in conjunto:
        sumas[(f['tipo_dia'], f['clase_id'], f['hour_of_day'])] += float(f['promedio_entradas'])
    for f in perfiles:
        assert abs(sumas[(f['tipo_dia'], f['clase_id'], f['hour_of_day'])] - float(f['promedio_entradas'])) < 1e-5
    assert len(perfiles) == 24 * 6 * 2 and len(conjunto) == 24 * 6 * 12 * 2

    figuras_vehiculos = ''.join(ficha_perfil(
        [f for f in perfiles if int(f['clase_id']) == clase], nombre,
        f'perfil_vehiculo_{clase}.svg', sitio) for clase, nombre in sorted(catalogo.items()))
    figuras_cruces = ''.join(ficha_perfil(
        [f for f in conjunto if f['clase_id'] == '1' and int(f['cruce_id']) == cruce], nombre,
        f'perfil_autos_cruce_{cruce}.svg', sitio) for cruce, nombre in sorted(catalogo_cruces.items()))

    orden = lambda f: (int(f.get('clase_id', '1')), TIPOS.index(f['tipo_dia']), int(f['hora_cambio']))
    filas_vehiculos = [[f['vehiculo'], f['tipo_dia'], f'{f["cambio"]} ({int(f["hora_cambio"]):02d}:00)',
                        nivel(f['antes_entradas_por_hora']), nivel(f['despues_entradas_por_hora']),
                        f'{float(f["diferencia_entradas_por_hora"]):+,.2f}', cambio(f['variacion_pct']), f['dias_pareados']]
                       for f in sorted(vehiculos, key=orden)]
    tabla_vehiculos = tabla(['Vehículo', 'Tipo de día', 'Frontera', 'Antes (entradas/h)', 'Después (entradas/h)', 'Diferencia (entradas/h)', 'Cambio', 'Días'],
                           filas_vehiculos, 'Comparaciones por vehículo · Ventanas de una hora')

    indice_dos = {(f['clase_id'], f['tipo_dia'], f['cambio']): f for f in dos_horas}
    filas_sensibilidad, filas_autos = [], []
    for f in sorted(vehiculos, key=orden):
        g = indice_dos[(f['clase_id'], f['tipo_dia'], f['cambio'])]
        definido = f['variacion_pct'] != '' and g['variacion_pct'] != ''
        cambia = definido and float(f['variacion_pct']) * float(g['variacion_pct']) < 0
        fila = [f['vehiculo'], f['tipo_dia'], f['cambio'], cambio(f['variacion_pct']), cambio(g['variacion_pct']), 'Cambia de signo' if cambia else 'No cambia de signo' if definido else 'Sin base']
        filas_sensibilidad.append(fila)
        if f['clase_id'] == '1':
            filas_autos.append(fila[1:])
    tabla_autos = tabla(['Tipo de día', 'Frontera', 'Una hora', 'Dos horas', 'Sensibilidad'], filas_autos,
                        'Autos, pickups y vans · Cambiar la ventana puede cambiar la lectura')
    tabla_sensibilidad = tabla(['Vehículo', 'Tipo de día', 'Frontera', 'Una hora', 'Dos horas', 'Sensibilidad'], filas_sensibilidad,
                               'Sensibilidad de las seis clases a la amplitud de la ventana')

    filas_cruces = [[f['cruce'], f['tipo_dia'], f['cambio'], nivel(f['antes_entradas_por_hora']),
                    nivel(f['despues_entradas_por_hora']), f'{float(f["diferencia_entradas_por_hora"]):+,.2f}', cambio(f['variacion_pct'])]
                   for f in sorted(cruces, key=lambda f: (TIPOS.index(f['tipo_dia']), int(f['hora_cambio']), int(f['cruce_id'])))]
    tabla_cruces = tabla(['Cruce', 'Tipo de día', 'Frontera', 'Antes (entradas/h)', 'Después (entradas/h)', 'Diferencia (entradas/h)', 'Cambio'],
                        filas_cruces, 'Autos por cruce · Ventanas de una hora')

    # Las diferencias absolutas por cruce, a diferencia de sus porcentajes, son aditivas.
    for f in vehiculos:
        if f['clase_id'] == '1':
            agregado = sum(float(g['diferencia_entradas_por_hora']) for g in cruces
                           if g['tipo_dia'] == f['tipo_dia'] and g['cambio'] == f['cambio'])
            assert abs(agregado - float(f['diferencia_entradas_por_hora'])) < 1e-5

    tabla_anual = tabla(['Año', 'Tipo de día', 'Frontera', 'Cambio', 'Días'],
                       [[f['ano'], f['tipo_dia'], f['cambio'], cambio(f['variacion_pct']), f['dias_pareados']]
                        for f in sorted(anual, key=lambda f: (f['ano'], TIPOS.index(f['tipo_dia']), int(f['hora_cambio']))) if f['clase_id'] == '1'],
                       'Autos por año · Ventanas de una hora; coberturas calendario diferentes')
    inicio = [f for f in cruces if f['tipo_dia'] == TIPOS[0] and f['cambio'] == 'Inicio Peak']
    menor = min(inicio, key=lambda f: float(f['variacion_pct']))
    mayor = max(inicio, key=lambda f: float(f['variacion_pct']))
    pequenos = [f for f in vehiculos if f['clase_id'] == '3' and f['tipo_dia'] == TIPOS[1] and f['cambio'] == 'Inicio Peak'][0]
    fechas = f'{auditoria["fecha_inicio"]} a {auditoria["fecha_fin"]}'

    secciones = f'''
<section id="perfiles"><h2>El mismo horario reúne decisiones distintas</h2>
<p class="intro">Estas seis figuras comparan entradas promedio por hora, sumando los cruces y dando el mismo peso a cada fecha. Las líneas verticales marcan el inicio de Peak a las 05:00 de lunes a viernes y a las 09:00 en fin de semana; Peak termina a las 21:00 en ambos casos. Cada panel usa su propia escala vertical: compara las formas y consulta las unidades antes de comparar alturas.</p>
<p class="pendiente">En pantallas pequeñas, desliza cada gráfica o tabla horizontalmente para recorrer su contenido completo.</p>
<p class="aviso"><strong>La pregunta económica:</strong> ¿qué patrones son compatibles con adelantar o retrasar una entrada ante una tarifa mayor? La hora también cambia las necesidades de viaje. Un salto de entradas en la frontera tarifaria es una asociación, y no permite separar esos dos mecanismos.</p>
<div class="perfiles-grid">{figuras_vehiculos}</div>
<p>El máximo de un perfil identifica una hora de mayor flujo de entradas, no necesariamente la de mayor congestión: no se observan velocidades, capacidad vial ni duración de los viajes.</p>
<details class="detalle"><summary>Comparar niveles y cambios de las seis clases</summary><p>Se compara [b−1, b) con [b, b+1) en las mismas fechas. Los porcentajes dividen promedios, no promedian porcentajes diarios. Un denominador cero se reporta como «Sin base».</p>{tabla_vehiculos}</details>
<p><a href="datos/perfil_horario_vehiculo.csv" download>Descargar los perfiles por vehículo</a> · <a href="datos/cambios_por_vehiculo.csv" download>Descargar las comparaciones de una hora</a></p>
</section>
<section id="sensibilidad"><h2>La lectura nocturna depende de la ventana</h2>
<p>Para autos, el aumento inmediato al terminar Peak cambia a una disminución al ampliar la comparación a dos horas. La ventana principal sigue siendo la de una hora, definida antes en la especificación; la de dos horas comprueba cuánto depende el resultado de esa elección.</p>
{tabla_autos}
<p>Una ventana de dos horas compara promedios por hora de [b−2, b) y [b, b+2), con el mismo peso por fecha. No implica que los viajes se hayan eliminado: la evolución habitual de la demanda, cambios de horario y de ruta pueden intervenir.</p>
<div class="dos"><article class="lectura"><h3>Porcentajes y magnitudes</h3><p>En camiones articulados, al comenzar Peak el fin de semana, las entradas pasan de {nivel(pequenos['antes_entradas_por_hora'])} a {nivel(pequenos['despues_entradas_por_hora'])} por hora ({cambio(pequenos['variacion_pct'])}). La diferencia es {float(pequenos['diferencia_entradas_por_hora']):+,.2f} entradas/h. Una base pequeña puede generar un porcentaje grande.</p></article>
<article class="lectura fin"><h3>Una señal compatible no demuestra causalidad</h3><p>Una caída al iniciar Peak es compatible con el incentivo del precio, pero también puede responder a la programación de entregas y otras rutinas. La coincidencia de signos y su persistencia entre ventanas no estiman elasticidades.</p></article></div>
<details class="detalle"><summary>Ver sensibilidad de todas las clases y separación por año</summary>{tabla_sensibilidad}<p>Separar años permite examinar persistencia descriptiva. La cobertura de 2025 y 2026 incluye periodos calendario distintos: estas diferencias no identifican un cambio anual limpio.</p>{tabla_anual}</details>
<p><a href="datos/sensibilidad_dos_horas.csv" download>Descargar sensibilidad de dos horas</a> · <a href="datos/sensibilidad_por_ano.csv" download>Descargar separación por año</a> · <a href="datos/sensibilidad_todos_los_dias.csv" download>Descargar sensibilidad con días de 23 horas</a></p>
</section>
<section id="cruces"><h2>El total de la zona oculta diferencias entre accesos</h2>
<p>Para autos, al iniciar Peak entre semana, {escape(menor['cruce'])} registra {cambio(menor['variacion_pct'])}, mientras {escape(mayor['cruce'])} registra {cambio(mayor['variacion_pct'])}. Estas diferencias muestran heterogeneidad; no prueban que los conductores se hayan desplazado de un cruce a otro.</p>
<p>Las siguientes figuras mantienen fija la clase —autos, pickups y vans— para comparar accesos. Las tablas descargables también contienen las combinaciones de las seis clases con los doce cruces. Las entradas por vías excluidas no se suman al flujo de la zona, incluso cuando el nombre del punto de detección menciona una de esas vías.</p>
<details class="detalle"><summary>Explorar los perfiles de autos en los doce cruces</summary><div class="perfiles-grid">{figuras_cruces}</div></details>
<details class="detalle"><summary>Ver niveles y cambios de autos por cruce</summary>{tabla_cruces}</details>
<p>Las diferencias absolutas de los cruces suman la diferencia de toda la zona. Los porcentajes no son aditivos y su promedio simple no recupera el cambio agregado.</p>
<p><a href="datos/perfil_horario_cruce_vehiculo.csv" download>Descargar perfiles por cruce y vehículo</a> · <a href="datos/cambios_autos_por_cruce.csv" download>Descargar cambios de autos por cruce</a> · <a href="datos/cambios_por_cruce_y_vehiculo.csv" download>Descargar cambios de las seis clases por cruce</a></p>
</section>
<section id="evaluacion"><h2>¿Qué dice esto sobre el impuesto pigouviano?</h2>
<p>En el modelo del curso, el impuesto correctivo ideal iguala el <strong>daño marginal externo en el óptimo social</strong>: t* = D′(Q*). No equivale al daño promedio ni a la tarifa que maximiza la recaudación. Para congestión vial, ese daño incluye el tiempo adicional impuesto a otros viajeros; los conteos de entradas no lo miden.</p>
<div class="dos"><article class="tarjeta"><h3>La tarifa publicada no es el precio de cada entrada</h3><p>La MTA publica para autos con E-ZPass 9 USD en Peak y 2.25 USD en Overnight, con cobro una vez al día. Exenciones, descuentos, entradas repetidas y créditos en túneles separan la franja horaria del pago individual. No podemos dividir un cambio porcentual de entradas por el cambio porcentual del peaje y llamarlo elasticidad.</p></article>
<article class="tarjeta"><h3>Taxis y FHV aportan contexto</h3><p>El régimen por viaje de taxis/FHV inscritos mantiene el mismo cargo entre Peak y Overnight. Su perfil ayuda a observar actividad horaria bajo otro régimen, pero sus clientes, rutas y decisiones son distintos: no constituyen automáticamente un grupo de control.</p></article></div>
<p>Las diapositivas de imposición óptima estudian también Ramsey: recaudar una cantidad dada considerando distorsiones y respuestas de demanda. Aquí las horas, rutas y medios de transporte pueden sustituirse, y esas respuestas no están identificadas. Tampoco hay datos de ingresos y alternativas de transporte para medir regresividad.</p>
<p class="aviso"><strong>Alcance económico:</strong> estos perfiles permiten localizar y comparar patrones de entradas. Para evaluar si la tarifa es óptima faltan demanda, tiempos de viaje, valor del tiempo y costos externos. Para atribuir cambios al programa se necesita un contrafactual defendible. Menos entradas no equivale por sí solo a mayor bienestar.</p>
<p>Material del curso: <cite>Externalidades, parte II: el modelo y el impuesto pigouviano</cite> (23 de noviembre de 2026), e <cite>Imposición óptima: cobrar lo necesario dañando lo menos posible</cite> (30 de noviembre de 2026), Diego Canales. Reglas institucionales: <a href="https://www.mta.info/fares-tolls/tolls/congestion-relief-zone/about">MTA: horarios, tarifas y créditos</a> y <a href="https://www.mta.info/fares-tolls/tolls/congestion-relief-zone/taxi-fhv-tolls">MTA: taxis y FHV</a>.</p>
</section>
'''
    pagina = pagina.replace('<section id="grafica">', secciones + '<section id="grafica">', 1)
    pagina = pagina.replace('Las entradas, de madrugada a la noche', 'Complemento: el día en bloques de tres horas', 1)
    pagina = pagina.replace('Un análisis descriptivo del tráfico en la zona de cobro de Nueva York: modelo económico, datos, gráfica y cambios por bloques de tres horas.',
                            'Perfiles horarios de seis clases de vehículos y doce cruces en Nueva York, cambios de tarifa, sensibilidad y alcance del impuesto pigouviano.')
    pagina = pagina.replace('Aquí puedes recorrer la pregunta, el método y los resultados por bloques de tres horas.',
                            'Compara perfiles por vehículo y cruce, los cambios alrededor de Peak y la sensibilidad de los resultados a la ventana elegida.')
    pagina = pagina.replace('<a href="#grafica">Gráfica y resultados</a>', '<a href="#perfiles">Perfiles por vehículo</a><a href="#cruces">Cruces</a><a href="#sensibilidad">Sensibilidad</a><a href="#evaluacion">El peaje</a><a href="#grafica">Tres horas</a>')
    pagina = pagina.replace('El análisis general compara ventanas alrededor de los cambios de tarifa. Esta visualización complementaria resume el día completo en bloques de tres horas para <strong>autos, pickups y vans</strong>, sumando los puntos de entrada. Permite observar cuándo sube y baja el flujo y cómo difieren los días entre semana de los fines de semana.',
                            'El análisis compara perfiles horarios y ventanas alrededor de los cambios de tarifa para las seis clases de vehículos y los doce cruces. Separa lunes a viernes de fines de semana y conserva los días completos. La comparación por bloques de tres horas de autos, pickups y vans se presenta como complemento.')
    pagina = pagina.replace('<span class="dato">8 bloques</span><p>Intervalos de tres horas que cubren las 24 horas del día.</p>',
                            f'<span class="dato">{len(catalogo)} clases</span><p>Perfiles horarios y comparaciones de una y dos horas.</p>')
    pagina = pagina.replace('<span class="dato">2 perfiles</span><p>Comparación entre semana y fin de semana, con el mismo peso para cada fecha.</p>',
                            f'<span class="dato">{len(catalogo_cruces)} cruces</span><p>Comparaciones por acceso y clase, con igual peso para cada fecha.</p>')
    pagina = pagina.replace('Esta figura se limita a autos, pickups y vans. No resume la respuesta de camiones, autobuses, motocicletas o taxis/FHV.',
                            'Los perfiles por clase describen seis grupos; el detalle visual por cruce y la figura de tres horas se limitan a autos, pickups y vans. Hay perfiles de todas las combinaciones en el CSV descargable.')
    pagina = pagina.replace('Desde la raíz del repositorio: <code>python analisis/tabla_tres_horas.py</code> genera la tabla desde los CSV originales; después, <code>python analisis/construir_sitio_congestion.py</code> genera esta página, la figura y la copia descargable de los resultados. Ambos scripts usan la biblioteca estándar de Python.',
                            'Desde la raíz del repositorio: <code>python analisis/reproducir_perfiles.py</code>. Valida los CSV originales y genera los perfiles, las comparaciones, la tabla de tres horas, las figuras y esta página. Usa las dependencias declaradas en requirements.txt; no descarga datos.')
    metodo = f'''<p>La muestra general contiene {auditoria['filas']:,} registros de {auditoria['dias']} fechas ({fechas}). La muestra principal conserva {auditoria['dias_completos']} días completos. Cada perfil por vehículo suma cruces dentro de la fecha y hora y luego promedia fechas; cada perfil conjunto mantiene fijos cruce y clase. La validación revisa claves, cobertura, faltantes, conteos no negativos y franjas tarifarias.</p>
<p>Los pasos siguientes describen únicamente el complemento de tres horas de autos. Para las fronteras se usan ventanas pareadas de una hora y, como sensibilidad, de dos horas. No se estiman efectos causales, elasticidades ni intervalos de inferencia.</p>'''
    pagina = pagina.replace('<ol class="pasos">', metodo + '<ol class="pasos">', 1)
    pagina = pagina.replace('</style>', '''.perfiles-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}.perfiles-grid .perfil{margin:0;min-width:0;padding:.5rem}.perfil .deslizar{overflow-x:auto}.perfil img{min-width:520px}.detalle{background:white;border:1px solid var(--borde);border-radius:12px;padding:1rem;margin:1.2rem 0}.detalle summary{cursor:pointer;font-weight:650}.detalle[open] summary{margin-bottom:1.2rem}.detalle .tabla{margin:1rem 0}.detalle th,.detalle td{font-size:.95rem}.detalle th:first-child{white-space:normal;min-width:10rem}@media(max-width:1050px){.perfiles-grid{grid-template-columns:1fr}.perfiles-grid .perfil{max-width:100%}}@media(max-width:700px){.perfil img{min-width:520px}}
</style>''', 1)
    descargas = ['perfil_horario_vehiculo.csv', 'perfil_horario_cruce_vehiculo.csv', 'cambios_por_vehiculo.csv',
                 'cambios_autos_por_cruce.csv', 'cambios_por_cruce_y_vehiculo.csv', 'sensibilidad_dos_horas.csv',
                 'sensibilidad_por_ano.csv', 'sensibilidad_todos_los_dias.csv']
    for nombre in descargas:
        shutil.copyfile(raiz / 'analisis/resultados' / nombre, sitio / 'datos' / nombre)
    informe = [
        'PERFILES HORARIOS Y ALCANCE ECONOMICO - INFORME TECNICO',
        'Generado desde los CSV del proyecto. No sustituye las conclusiones personales.',
        f'Cobertura: {fechas}. Dias completos: {auditoria["dias_completos"]}.',
        'Unidades: entradas promedio por hora; igual peso por fecha.',
        'Perfil por clase: suma de cruces dentro de fecha y hora, despues promedio de fechas.',
        'Perfil conjunto: mantiene fijos cruce y clase; no suma entradas por vias excluidas.',
        'Fronteras: inicio 05 L-V o 09 fin de semana; fin 21 ambos.',
        'Comparaciones: 100*(promedio posterior/promedio anterior-1).',
        '', 'AUTOS: SENSIBILIDAD DE LAS COMPARACIONES',
        *[' | '.join(f) for f in filas_autos],
        '', 'SENSIBILIDAD DE LAS SEIS CLASES',
        *[' | '.join(f) for f in filas_sensibilidad],
        '', 'AUTOS POR CRUCE: NIVELES, DIFERENCIAS Y PORCENTAJES',
        *[' | '.join(f) for f in filas_cruces],
        '', 'VALIDACIONES',
        'La suma de perfiles de cruces recupera cada perfil vehicular.',
        'La suma de diferencias absolutas de cruces recupera cada diferencia agregada de autos.',
        'No se promedian porcentajes simples entre cruces.',
        '', 'ALCANCE ECONOMICO',
        't*=D\'(Q*) es una condicion teorica, no una estimacion de este proyecto.',
        'Entradas no miden demoras; no hay demanda identificada ni costos externos.',
        'La franja no equivale a precio pagado: cobro diario de autos, creditos y exenciones.',
        'Taxis/FHV no son automaticamente un control causal.',
        'Cambios de signo entre ventanas indican sensibilidad; no una respuesta causal.',
        'Diferencias de perfiles no identifican elasticidades ni sustitucion de rutas.',
        'Los anos tienen coberturas calendario distintas. No se estima regresividad.',
        '', 'REPRODUCCION', 'python analisis/reproducir_perfiles.py',
    ]
    (raiz / 'analisis/resultados/informe_perfiles_economicos.txt').write_text('\n'.join(informe) + '\n', encoding='utf-8')
    return pagina
