"""Reorganiza la pagina segun INSTRUCCIONES_CODEX, conservando generacion."""
import csv
import json
import re
from html.parser import HTMLParser
from grafica_objetivo import cargar_cambios, contar_coincidencias

AUTOR='Isaac Lucio Acosta Estrada'

class Bloques(HTMLParser):
    def __init__(self,texto):
        super().__init__(convert_charrefs=False)
        self.texto=texto;self.lineas=[0]
        for m in re.finditer('\n',texto):self.lineas.append(m.end())
        self.pila=[];self.bloques=[]
        self.feed(texto)
    def posicion(self):
        l,c=self.getpos();return self.lineas[l-1]+c
    def handle_starttag(self,tag,attrs):
        if tag in ['section','div','details','figure','article']:
            self.pila.append((tag,dict(attrs),self.posicion()))
    def handle_endtag(self,tag):
        if tag not in ['section','div','details','figure','article']:return
        assert self.pila and self.pila[-1][0]==tag,(tag,self.pila[-1] if self.pila else None)
        t,a,inicio=self.pila.pop();fin=self.posicion()+len(f'</{tag}>')
        self.bloques.append((inicio,t,a,self.texto[inicio:fin]))
    def seleccion(self,tag,clase=None):
        return [b[3] for b in sorted(self.bloques) if b[1]==tag and (clase is None or clase in b[2].get('class','').split())]
    def ids(self):return {a['id']:t for _,_,a,t in self.bloques if 'id' in a}

def contenido(seccion):return seccion[seccion.index('>')+1:seccion.rfind('</section>')]
def quitar_aviso(texto):return re.sub(r'<p class="aviso">[\s\S]*?</p>','',texto)
def descargas(texto):
    return ''.join(p for p in re.findall(r'<p(?: [^>]*)?>[\s\S]*?</p>',texto) if 'download' in p)

def finalizar_pagina(pagina,raiz):
    partes=Bloques(pagina).ids()
    aciertos,total=contar_coincidencias(cargar_cambios())
    assert (aciertos,total)==(5,20)
    auditoria=json.loads((raiz/'analisis/resultados/auditoria.json').read_text(encoding='utf-8'))
    pregunta=partes['pregunta'].replace('horario de tarifa alta,','horario de tarifa alta (Peak),',1)
    resumen=f'''<section id="resumen"><div class="etiqueta">El hallazgo en una figura</div>
<h2>El ritmo del día, la predicción y los cambios observados</h2>
<p>La figura conecta el perfil horario de autos con las comparaciones de las seis clases en las fronteras de tarifa. El conteo resume coincidencias de signo: {aciertos} de {total} para las cinco clases con tarifa variable en el régimen general; taxis/FHV se muestran como referencia.</p>
<figure class="objetivo-principal"><div class="deslizar" role="region" tabindex="0" aria-label="Resumen del objetivo; desplazamiento horizontal en pantallas pequeñas"><img src="figuras/resumen_objetivo.svg" width="1600" height="900" alt="5 de 20 cambios coinciden con el signo que predice el precio, excluyendo taxis/FHV. La figura une el perfil de autos y los cambios al iniciar y terminar Peak por clase y tipo de día."></div><figcaption>De izquierda a derecha: el ritmo horario de autos, el cambio al iniciar la tarifa alta y el cambio al terminarla. La zona verde marca la dirección que predice el precio; ✓ indica coincidencia.</figcaption></figure>
<p><a href="figuras/resumen_objetivo.png" download>Descargar resumen (PNG)</a> · <a href="figuras/resumen_objetivo.svg" download>Descargar versión vectorial (SVG)</a></p></section>'''
    puente=Bloques(partes['modelo']).ids()['externalidad-peaje']
    modelo=f'''<section id="modelo"><h2>El modelo y la predicción</h2>{puente}
<p class="intro">Manteniendo lo demás constante, el incentivo del precio sugiere menos entradas al comenzar la tarifa alta (Peak) y más al comenzar la tarifa baja (Overnight). Los perfiles y las comparaciones siguientes permiten contrastar esa predicción descriptiva simple.</p></section>'''
    metodo=f'''<section id="metodo"><h2>Los datos: de los registros a la gráfica</h2>
<p>Fuente: Metropolitan Transportation Authority (MTA), <cite>MTA Congestion Relief Zone Vehicle Entries: Beginning 2025</cite>. Se usan los tres CSV locales, con cobertura del 5 de enero de 2025 al 21 de noviembre de 2026: {auditoria['filas']:,} registros, {auditoria['dias']} fechas, doce cruces y seis clases.</p>
<p>La unidad de registro es fecha, hora local de Nueva York, cruce y clase. La muestra principal conserva {auditoria['dias_completos']} días completos: 490 de lunes a viernes, incluidos festivos, y 194 de fin de semana. Los dos días de 23 horas se separan para las comprobaciones de sensibilidad. Se usa <code>crz_entries</code>; las entradas por vías excluidas se analizan por separado.</p>
<div class="dos"><article class="tarjeta"><h3>Horarios y tarifas</h3><p>Peak: 05:00–21:00 de lunes a viernes y 09:00–21:00 sábados y domingos. El resto es Overnight. Para autos con E-ZPass, la tarifa publicada es 9 USD y 2.25 USD, respectivamente, con cobro una vez al día. Hay créditos, descuentos y exenciones. En el régimen inscrito de taxis/FHV el cargo por viaje no cambia entre franjas.</p></article><article class="tarjeta"><h3>La comparación</h3><p>Primero se suman entradas dentro de cada fecha y hora, manteniendo el grupo de interés; después se promedian fechas con igual peso. Se emparejan la hora anterior y posterior a la frontera en las mismas fechas. La sensibilidad amplía cada ventana a dos horas.</p></article></div>
<p class="formula">Cambio (%) = 100 × (promedio posterior / promedio anterior − 1).</p>
<p>Se comparan promedios, no se promedian porcentajes diarios. Una base cero se reporta como indefinida. Los resultados incluyen niveles, diferencias absolutas, porcentajes y número de fechas.</p>
<details class="detalle"><summary>Reproducir el análisis y la página</summary><p>Desde la raíz: <code>python analisis/reproducir_perfiles.py</code>. Valida los CSV, genera perfiles y comparaciones, ejecuta <code>grafica_objetivo.py</code> y construye esta página. No descarga observaciones nuevas. Los resultados están en <code>analisis/resultados/</code>.</p></details></section>'''
    p=Bloques(partes['perfiles'])
    figura_perfiles=p.seleccion('figure')[0]
    detalles_perfiles=p.seleccion('details')
    general=partes['grafica'].replace('Primero, el día completo: una mirada a los autos','Autos por bloques de tres horas')
    general=quitar_aviso(general)
    dia=f'''<section id="perfiles"><h3>5.1 · El día completo</h3><p>La vista conjunta compara el ritmo horario de las seis clases. Cada panel usa su propia escala vertical, desde cero; compara las formas y consulta las unidades antes de comparar niveles.</p>{figura_perfiles}
{''.join(detalles_perfiles)}
<h4>Las fronteras en el contexto horario de los autos</h4>{Bloques(partes['hallazgo']).seleccion('figure')[0]}
{descargas(partes['hallazgo'])}
<details class="detalle"><summary>Complemento: bloques de tres horas</summary><p>Estos bloques resumen el día, pero no coinciden necesariamente con las fronteras de tarifa.</p>{general}</details></section>'''
    figuras_comparacion=Bloques(partes['comparacion-vehiculos']).seleccion('figure')
    iniciar=f'''<section id="comparacion-vehiculos"><h3>5.2 · Al iniciar Peak</h3><p>La columna de inicio compara las horas que comienzan a las 04:00 y 05:00 entre semana y a las 08:00 y 09:00 en fin de semana. La segunda columna anticipa el fin de Peak. Cada columna mantiene la misma escala entre ambos tipos de día.</p>{''.join(figuras_comparacion)}{descargas(partes['comparacion-vehiculos'])}</section>'''
    s=Bloques(partes['sensibilidad'])
    terminar=f'''<section id="sensibilidad"><h3>5.3 · Al terminar Peak y sensibilidad</h3><p>La comparación inmediata usa 20:00–21:00 frente a 21:00–22:00. Con dos horas se comparan promedios por hora de 19:00–21:00 y 21:00–23:00. En autos, el signo cambia al ampliar la ventana.</p>{s.seleccion('div','tabla')[0]}{''.join(s.seleccion('details'))}{descargas(partes['sensibilidad'])}</section>'''
    cruces=contenido(partes['cruces'])
    cruces=re.sub(r'<details\b[^>]*>|</details>|<summary>[\s\S]*?</summary>','',cruces)
    cruces=re.sub(r'<h2>[\s\S]*?</h2>','',cruces,count=1)
    cruces=f'<details class="detalle" id="cruces"><summary>Cruces: heterogeneidad, doce perfiles y tabla de autos</summary>{cruces}</details>'
    resultados=f'<section id="resultados"><h2>Resultados: del día completo a las fronteras</h2>{dia}{iniciar}{terminar}{cruces}</section>'
    evaluacion='''<section id="evaluacion"><h2>¿Qué dice esto sobre el impuesto pigouviano?</h2>
<p>El impuesto correctivo ideal iguala el daño marginal externo en el óptimo social: <strong>t* = D′(Q*)</strong>. Para congestión vial, ese daño incluye las demoras impuestas a otros viajeros. No equivale al daño promedio ni a la tarifa que maximiza la recaudación.</p>
<p>Los perfiles sugieren posibilidades de ajuste distintas según vehículos, horarios y accesos. Las rutinas laborales, de reparto y ocio, además de los regímenes de cobro, forman parte de la lectura económica. La recaudación y la corrección de externalidades son objetivos distintos: una tarifa no se vuelve óptima solo por recaudar o reducir entradas.</p>
<p>Las diapositivas de imposición óptima estudian también Ramsey: recaudar una cantidad dada considerando respuestas de demanda y equidad. Las horas, rutas y medios de transporte pueden sustituirse; las comparaciones de flujo no proporcionan las elasticidades necesarias para aplicar esa regla.</p></section>'''
    limites='''<section id="limites"><h2>Qué permite explicar este análisis</h2><p>El análisis describe diferencias de entradas por horario, vehículo, acceso y tipo de día. La demanda también cambia con la hora. Para atribuir un cambio al peaje se necesitaría un contrafactual defendible.</p><ul>
<li>No hay un periodo anterior al programa ni un grupo de comparación que permita identificar el efecto causal.</li>
<li>El conteo de 5 de 20 resume signos observados; no es una prueba estadística de eficacia ni implica que el peaje funcione solo en cinco casos.</li>
<li>Las cinco clases del conteo corresponden al régimen general de tarifa variable; las clases agregadas pueden incluir exenciones y no observamos los pagos efectivos. Taxis/FHV inscritos se excluyen por su cargo constante entre franjas y no son automáticamente un control causal.</li>
<li>Las entradas no equivalen a vehículos únicos ni permiten calcular recaudación. La tarifa nominal difiere del costo de una entrada según cobro diario, créditos y exenciones.</li>
<li>Sin velocidades, tiempos de viaje, valor del tiempo y costos externos no se miden congestión efectiva, bienestar, elasticidad o peaje óptimo.</li>
<li>Rutinas, clima, estacionalidad y composición de rutas pueden explicar parte de los patrones. No hay datos de ingresos y alternativas de transporte para medir regresividad.</li>
<li>Las ventanas cambian la lectura de algunos resultados. La separación por año usa coberturas calendario distintas; la hora repetida de otoño no se distingue explícitamente en el archivo horario.</li></ul></section>'''
    presentacion=f'''<section id="presentacion"><h2>Presentación del proyecto</h2><p>Versión de cuatro diapositivas: pregunta y modelo, datos MTA, historia de los resultados y gráfica de síntesis.</p><p><strong>Integrante único:</strong> {AUTOR}.</p><p><a href="descargas/presentacion_congestion_corta.pptx" download>Descargar PowerPoint (4 diapositivas)</a> · <a href="descargas/presentacion_congestion_corta.pdf" download>Descargar PDF (4 diapositivas)</a></p></section>'''
    bloques=[pregunta,resumen,modelo,metodo,resultados,evaluacion,limites,partes['conclusiones'],presentacion,partes['fuentes']]
    a=pagina.index('<main>')+len('<main>');b=pagina.index('</main>')
    pagina=pagina[:a]+'\n'+'\n'.join(bloques)+'\n'+pagina[b:]
    nav='''<nav aria-label="Contenido"><a href="#pregunta">Pregunta</a><a href="#resumen">Resumen</a><a href="#modelo">Modelo</a><a href="#metodo">Datos</a><a href="#resultados">Resultados</a><a href="#evaluacion">Evaluación</a><a href="#limites">Límites</a><a href="#conclusiones">Conclusiones</a><a href="#presentacion">Presentación</a><a href="#fuentes">Fuentes</a></nav>'''
    pagina=re.sub(r'<nav aria-label="Contenido">[\s\S]*?</nav>',nav,pagina,count=1)
    pagina=pagina.replace('Autor: pendiente de confirmar.',f'Autor: {AUTOR}.')
    pagina=pagina.replace('aumentan 6 de las seis clases','aumentan las seis clases')
    pagina=pagina.replace('aumentan 6 de las 6 clases','aumentan las seis clases')
    pagina=pagina.replace('Compara perfiles por vehículo y cruce, los cambios alrededor de Peak y la sensibilidad de los resultados a la ventana elegida.',
                            'Recorre la pregunta, el resumen del hallazgo, el modelo económico y los resultados por vehículo, horario y acceso.')
    pagina=pagina.replace('</style>','''.objetivo-principal{margin:1.5rem 0;background:white;border:1px solid var(--borde);border-radius:16px;overflow:hidden}.objetivo-principal .deslizar{overflow-x:auto}.objetivo-principal img{display:block;width:100%;height:auto;min-width:1100px}.objetivo-principal figcaption{padding:1rem 1.5rem}#resultados>section{margin:2.5rem 0}\n</style>''',1)
    (raiz/'analisis/resultados/conteo_prediccion_objetivo.json').write_text(json.dumps(dict(coincidencias=aciertos,total=total,
       excluidos='Taxis y FHV',clases_regimen_general=5,ventana_horas=1,interpretacion='Conteo descriptivo de signos, sin identificacion causal'),ensure_ascii=False,indent=2),encoding='utf-8')
    return pagina
