"""Integra composicion y mapa del segundo paquete en el generador existente."""
import csv
import shutil
from html import escape
from perfiles_economicos import tabla

def enriquecer_pagina(pagina,raiz):
    origen=raiz/'analisis/resultados/composicion_clases_cruces.csv'
    with origen.open(encoding='utf-8-sig',newline='') as archivo:filas=list(csv.DictReader(archivo))
    clases=[f for f in filas if f['agrupacion']=='Clase de vehículo']
    cruces=[f for f in filas if f['agrupacion']=='Cruce']
    assert len(clases)==6 and len(cruces)==12
    assert clases[1]['nombre']=='Taxis y FHV'
    total=sum(float(f['entradas_dia_todos']) for f in clases)
    tablas=[]
    for nombre,grupo in [('Clases de vehículo',clases),('Cruces de entrada',cruces)]:
        valores=[[f['nombre'],f"{float(f['entradas_dia_todos']):,.0f}",f"{float(f['participacion_pct']):.2f}%"] for f in grupo]
        tablas.append(tabla(['Clase' if grupo is clases else 'Cruce','Entradas/día','Participación'],valores,nombre+' · Promedio de los días completos'))
    bloque=f'''<div id="composicion-datos"><h3>Quién entra y por dónde</h3>
<p>Las clases suman aproximadamente <strong>{total:,.0f} entradas por día</strong>. Cada promedio suma las 24 horas y pondera los tipos de día por sus 490 y 194 fechas; la participación usa el mismo total para clases y cruces.</p><div class="composicion-columnas">{''.join(tablas)}</div>
<p class="pendiente">Las filas se ordenan de mayor a menor volumen. Las participaciones pueden no sumar exactamente 100% por redondeo. Son entradas, no vehículos únicos.</p>
<p><a href="datos/composicion_clases_cruces.csv" download>Descargar composición por clase y cruce (CSV)</a></p></div>'''
    marca='<details class="detalle"><summary>Reproducir el análisis y la página</summary>'
    assert pagina.count(marca)==1
    pagina=pagina.replace(marca,bloque+marca,1)
    mapa='''<section id="mapa-cruces"><h3>Cruces: dónde y cuándo</h3>
<p>El plano esquemático ubica los doce accesos de forma aproximada. El área de cada dona es proporcional a las entradas promedio por día y sus porciones muestran la mezcla de vehículos. Los mapas de calor usan una escala común de entradas por hora; el punto marca la hora de mayor flujo de cada cruce.</p>
<figure class="mapa-cruces"><div class="deslizar" role="region" tabindex="0" aria-label="Mapa esquemático y perfiles horarios por cruce; desplazamiento horizontal en pantallas pequeñas"><img src="figuras/mapa_cruces.svg" width="1600" height="960" alt="Plano esquemático de doce cruces de Manhattan: el área de las donas indica entradas diarias y sus colores la mezcla de vehículos. Dos mapas de calor muestran el flujo horario entre semana y fin de semana, con puntos en los máximos. Mide volumen, no congestión."></div><figcaption>Volumen de entradas por cruce, mezcla de vehículos y hora de mayor flujo. No mide congestión: no hay velocidades ni tiempos de viaje.</figcaption></figure>
<p class="pendiente">El contorno y las ubicaciones se dibujan con coordenadas aproximadas; no es un mapa de navegación ni se descargaron datos geográficos.</p>
<p><a href="figuras/mapa_cruces.png" download>Descargar mapa y perfiles (PNG)</a> · <a href="figuras/mapa_cruces.svg" download>Versión vectorial (SVG)</a></p></section>'''
    marca='<details class="detalle" id="cruces">'
    assert pagina.count(marca)==1
    pagina=pagina.replace(marca,mapa+marca,1)
    pagina=pagina.replace('Versión de cuatro diapositivas: pregunta y modelo, datos MTA, historia de los resultados y gráfica de síntesis.',
                            'Versión de cinco diapositivas: contexto y modelo, composición de los datos MTA, historia de los resultados, síntesis y mapa de cruces.')
    pagina=pagina.replace('(4 diapositivas)','(5 diapositivas)')
    pagina=pagina.replace('El hallazgo en una figura</div>','El hallazgo en una figura</div>',1)
    pagina=pagina.replace('el ritmo horario de autos, el cambio al iniciar la tarifa alta',
                            'el ritmo horario de autos —con taxis/FHV en gris como contexto—, el cambio al iniciar la tarifa alta',1)
    pagina=pagina.replace('La figura conecta el perfil horario de autos con las comparaciones de las seis clases',
                            'La figura conecta el perfil horario de autos —y en gris la segunda clase con más entradas por día, taxis/FHV— con las comparaciones de las seis clases',1)
    pagina=pagina.replace('</style>','''.composicion-columnas{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem;margin:1.3rem 0;align-items:start}.composicion-columnas .tabla{min-width:0}.composicion-columnas table{min-width:430px;font-size:.95rem}.composicion-columnas th,.composicion-columnas td{padding:.7rem .8rem}.composicion-columnas th:first-child{white-space:normal;min-width:10rem}.mapa-cruces{margin:1.5rem 0;background:white;border:1px solid var(--borde);border-radius:16px;overflow:hidden}.mapa-cruces .deslizar{overflow-x:auto}.mapa-cruces img{display:block;width:100%;height:auto;min-width:1100px}.mapa-cruces figcaption{padding:1rem 1.5rem}@media(max-width:1050px){.composicion-columnas{grid-template-columns:1fr}}\n</style>''',1)
    shutil.copy2(origen,raiz/'sitio/datos/composicion_clases_cruces.csv')
    compartir = '''<aside id="compartir" class="compartir-qr"><div><h2>Abre la página en tu celular</h2><p>Escanea el código QR con la cámara del celular para entrar al proyecto.</p><p><a href="https://proyecto-m5-six.vercel.app/">proyecto-m5-six.vercel.app</a></p><p><a href="figuras/qr_sitio.png" download>Descargar QR (PNG)</a> · <a href="figuras/qr_sitio.svg" download>Descargar QR (SVG)</a></p></div><a href="https://proyecto-m5-six.vercel.app/" aria-label="Abrir la página del proyecto"><img src="figuras/qr_sitio.svg" width="240" height="240" alt="Código QR que abre la página pública del proyecto de congestión de Nueva York."></a></aside>'''
    pagina = pagina.replace('<section id="fuentes">', compartir + '<section id="fuentes">', 1)
    pagina = pagina.replace('<a href="#fuentes">Fuentes</a>', '<a href="#compartir">Compartir</a><a href="#fuentes">Fuentes</a>', 1)
    pagina = pagina.replace('</style>', '.compartir-qr{display:grid;grid-template-columns:minmax(0,1fr) 260px;gap:2rem;align-items:center;background:white;border:1px solid var(--borde);border-radius:16px;padding:1.5rem;margin:3rem 0}.compartir-qr img{display:block;width:240px;max-width:100%;height:auto;margin:auto;background:white}.compartir-qr h2{margin-top:0}@media(max-width:700px){.compartir-qr{grid-template-columns:1fr}.compartir-qr>a{justify-self:center}}\n</style>', 1)
    return pagina
