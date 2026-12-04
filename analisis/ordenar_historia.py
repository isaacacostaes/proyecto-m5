"""Orden editorial y sintesis de las comparaciones ya calculadas."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from grafica_resumen import cargar, generar

ORDEN = ['pregunta','modelo','grafica','perfiles','hallazgo','comparacion-vehiculos',
         'sensibilidad','cruces','evaluacion','sintesis','presentacion','metodo','limites','conclusiones','fuentes']


def sintesis(raiz):
    with (raiz/'analisis/resultados/cambios_por_vehiculo.csv').open(encoding='utf-8-sig',newline='') as f:
        filas=list(csv.DictReader(f))
    assert len(filas)==24
    claves=[('Lunes a viernes','Inicio Peak'),('Lunes a viernes','Fin Peak'),
            ('Fin de semana','Inicio Peak'),('Fin de semana','Fin Peak')]
    nombres={int(f['clase_id']):f['vehiculo'] for f in filas}
    with plt.rc_context({'font.family':'Arial','svg.fonttype':'none','svg.hashsalt':'sintesis-final-v1','text.color':'#172d43'}):
        fig,ax=plt.subplots(figsize=(16,8.8))
        fig.subplots_adjust(left=.265,right=.97,bottom=.25,top=.70)
        fig.text(.04,.94,'El cambio depende del vehículo, del día y de la frontera',fontsize=25,fontweight='bold')
        fig.text(.04,.88,'Cambio porcentual de entradas por hora · Ventanas de una hora · Suma de los doce cruces',fontsize=18)
        ax.set(xlim=(-.5,3.5),ylim=(5.5,-.5))
        ax.set_xticks(range(4),['Lunes a viernes\nInicio 05:00','Lunes a viernes\nFin 21:00',
                              'Fin de semana\nInicio 09:00','Fin de semana\nFin 21:00'])
        ax.xaxis.tick_top()
        ax.set_yticks(range(6),['Autos, pickups y vans','Camiones de una unidad','Camiones articulados',
                               'Autobuses','Motocicletas','Taxis y FHV*'])
        ax.tick_params(length=0,labelsize=17,pad=12)
        for lado in ax.spines.values(): lado.set_visible(False)
        for clase in range(1,7):
            for col,(tipo,cambio) in enumerate(claves):
                f=next(f for f in filas if int(f['clase_id'])==clase and f['tipo_dia']==tipo and f['cambio']==cambio)
                valor=float(f['variacion_pct'])
                color='#0039a6' if valor>0 else '#a44213' if valor<0 else '#526275'
                fondo='#eaf3fc' if valor>0 else '#faeee7' if valor<0 else '#eef1f4'
                ax.add_patch(Rectangle((col-.49,clase-1-.47),.98,.94,facecolor=fondo,edgecolor='white'))
                ax.text(col,clase-1,f'{valor:+.2f}%'.replace('-','−'),ha='center',va='center',
                        color=color,fontsize=23,fontweight='bold')
        fig.text(.04,.16,'Azul: más entradas. Naranja: menos. El color muestra el signo; el número, la magnitud.',fontsize=17)
        fig.text(.04,.11,'Sensibilidad: el aumento nocturno de autos pasa a caída con dos horas: −10.85% entre semana y −10.00% en fin de semana.',fontsize=15)
        fig.text(.04,.066,'*Taxis/FHV inscritos: cargo por viaje constante. Comparación descriptiva; no identifica efecto causal ni elasticidad.',fontsize=15)
        fig.text(.04,.025,'Fuente: CSV del proyecto, MTA; 684 días completos, 05 ene 2025–21 nov 2026. Los niveles están en las tablas descargables.',fontsize=15)
        ruta=raiz/'sitio/figuras/sintesis_analisis_vehiculos.svg'
        fig.savefig(ruta,metadata={'Date':None,'Creator':'ordenar_historia.py'})
        ruta.write_text('\n'.join(l.rstrip() for l in ruta.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8')
        fig.savefig(raiz/'sitio/figuras/sintesis_analisis_vehiculos.png',dpi=160)
        plt.close(fig)
    return filas


def integrar_orden(pagina,raiz):
    import re
    datos=cargar(raiz)
    generar(raiz,datos)
    generar(raiz,datos,movil=True)
    filas=sintesis(raiz)
    secciones={m.group(1):m.group(0) for m in re.finditer(r'<section id="([^"]+)">[\s\S]*?</section>',pagina)}
    assert len(secciones)==14 and set(secciones)==set(ORDEN)-{'sintesis','presentacion'}|{'tabla'}
    secciones['grafica']=secciones['grafica'].replace('Complemento: el día en bloques de tres horas','Primero, el día completo: una mirada a los autos')
    secciones['grafica']=secciones['grafica'].replace('</section>',
        '<details class="detalle"><summary>Consultar los niveles y cambios por bloque de tres horas</summary>'+secciones.pop('tabla')+'</details></section>')
    inicio=secciones['perfiles'].index('<p class="intro">')
    fin=secciones['perfiles'].index('</p>',inicio)+4
    secciones['perfiles']=secciones['perfiles'][:inicio]+'''<p class="intro">Ahora ampliamos la vista a las seis clases. La figura conjunta conserva las 24 horas y compara entre semana con fin de semana, sumando los doce cruces. Las marcas de 05:00 y 09:00 indican el inicio de Peak de cada tipo de día; 21:00 marca su fin. Cada panel tiene su propia escala vertical: compara las formas y consulta las unidades antes de comparar niveles.</p>'''+secciones['perfiles'][fin:]
    figura='''<figure class="resumen-todos"><picture><source media="(max-width:700px)" srcset="figuras/resumen_perfiles_vehiculos_movil.svg"><img src="figuras/resumen_perfiles_vehiculos.svg" width="1600" height="1600" alt="Resumen de las seis clases de vehículo: perfiles de entradas por hora de lunes a viernes y fin de semana; fronteras Peak marcadas. Cada panel tiene escala vertical propia desde cero."></picture><figcaption>Esta vista reúne los perfiles del día completo. El flujo cambia con el vehículo y el tipo de día; las entradas por sí solas no miden congestión ni separan el efecto del peaje de la demanda horaria.</figcaption></figure><p><a href="figuras/resumen_perfiles_vehiculos.png" download>Descargar los seis perfiles juntos (PNG)</a> · <a href="figuras/resumen_perfiles_vehiculos.svg" download>Versión vectorial (SVG)</a></p>'''
    marca='<details class="detalle"><summary>Explorar los seis perfiles por vehículo</summary>'
    assert marca in secciones['perfiles']
    secciones['perfiles']=secciones['perfiles'].replace(marca,figura+marca,1)
    suben=sum(float(f['variacion_pct'])>0 for f in filas if f['tipo_dia']=='Lunes a viernes' and f['cambio']=='Inicio Peak')
    secciones['sintesis']=f'''<section id="sintesis"><div class="etiqueta">Síntesis del análisis</div><h2>Una figura para reunir los resultados</h2>
<p>Después de observar el día completo y revisar las fronteras, esta matriz reúne los cambios de las seis clases en las cuatro comparaciones. Cada celda usa la misma definición: porcentaje entre promedios horarios anterior y posterior, con las mismas fechas.</p>
<figure class="resumen-todos matriz-sintesis"><div class="deslizar" role="region" tabindex="0" aria-label="Matriz de síntesis; desplazamiento horizontal en pantallas pequeñas"><img src="figuras/sintesis_analisis_vehiculos.svg" width="1600" height="880" alt="Matriz de seis vehículos por cuatro fronteras de tarifa. Azul indica aumento y naranja disminución; cada celda contiene el porcentaje exacto."></div><figcaption>Los signos varían por vehículo, tipo de día y frontera. Un porcentaje grande no implica una cantidad grande ni mayor daño externo; los niveles y las ventanas de dos horas permanecen en las tablas.</figcaption></figure>
<div class="dos"><article class="lectura"><h3>Qué reúnen los resultados</h3><p>Al iniciar Peak entre semana aumentan {suben} de las seis clases; en fin de semana disminuyen los dos tipos de camiones. La comparación de una hora muestra diferencias de flujo, sin identificar su causa.</p></article><article class="lectura fin"><h3>Qué impide una lectura causal simple</h3><p>El aumento nocturno de autos cambia a una caída con ventanas de dos horas. Las rutinas, la composición de rutas y los regímenes de cobro también importan. No se pueden calcular elasticidades o el peaje óptimo con estos conteos.</p></article></div>
<p><a href="figuras/sintesis_analisis_vehiculos.png" download>Descargar la síntesis (PNG)</a> · <a href="figuras/sintesis_analisis_vehiculos.svg" download>Versión vectorial (SVG)</a></p></section>'''
    secciones['presentacion']='''<section id="presentacion"><h2>Presentación del proyecto</h2><p>La presentación recorre la fuente MTA y la muestra, el modelo de externalidades, el método, los perfiles, los cambios alrededor de Peak y la síntesis con conclusiones limitadas a la evidencia.</p><p><a href="descargas/presentacion_congestion.pptx" download>Descargar PowerPoint</a> · <a href="descargas/presentacion_congestion.pdf" download>Descargar PDF</a> · <a href="descargas/presentacion_congestion.html">Abrir presentación en el navegador</a></p></section>'''
    comienzo=pagina.index('<main>')+len('<main>')
    final=pagina.index('</main>')
    pagina=pagina[:comienzo]+'\n'+ '\n'.join(secciones[k] for k in ORDEN)+'\n'+pagina[final:]
    nav='''<nav aria-label="Contenido"><a href="#pregunta">Pregunta</a><a href="#modelo">Modelo</a><a href="#grafica">Vista general</a><a href="#perfiles">Vehículos</a><a href="#hallazgo">Cambios de autos</a><a href="#comparacion-vehiculos">Comparación</a><a href="#sintesis">Síntesis</a><a href="#presentacion">Presentación</a><a href="#metodo">Método</a></nav>'''
    pagina=re.sub(r'<nav aria-label="Contenido">[\s\S]*?</nav>',nav,pagina,count=1)
    pagina=pagina.replace('</style>','''.resumen-todos{margin:1.5rem 0;background:white;border:1px solid var(--borde);border-radius:16px;overflow:hidden}.resumen-todos picture,.resumen-todos img{display:block;width:100%;height:auto;min-width:0}.resumen-todos figcaption{padding:1rem 1.5rem}.matriz-sintesis .deslizar{overflow-x:auto}.matriz-sintesis img{min-width:850px}@media(min-width:701px){.perfil img{min-width:0}}\n</style>''',1)
    (raiz/'analisis/resultados/nota_orden_y_sintesis.txt').write_text(
        'ORDEN EDITORIAL Y SINTESIS\nGeneral de autos por tres horas; seis perfiles; fronteras de autos; comparaciones entre clases; sensibilidad; cruces; evaluacion economica; matriz de sintesis; presentacion.\nSe conservan todas las tablas y fuentes. La matriz reutiliza las 24 variaciones de una hora. Los perfiles muestran los 288 promedios existentes; no se cambian datos o metricas.\n',encoding='utf-8')
    return pagina
