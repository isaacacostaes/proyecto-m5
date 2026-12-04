"""Genera una presentacion editable, HTML y PDF desde los resultados del curso.

PPTX y HTML usan biblioteca estandar. El PDF usa Playwright/Edge si estan
disponibles; no descarga dependencias ni datos.
"""
from pathlib import Path
import base64
import csv
import html
import json
import shutil
import struct
from ooxml_presentacion import escribir_pptx

RAIZ=Path(__file__).resolve().parents[1]
SALIDA=RAIZ/'presentacion'
TINTA='#172d43'
AZUL='#096bce'
NARANJA='#a44213'

def leer(nombre):
    with (RAIZ/'analisis/resultados'/nombre).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def texto(s,t,x,y,w,h,size=28,bold=False,color=TINTA):
    s['elements'].append(dict(kind='text',text=t,x=x,y=y,w=w,h=h,size=size,bold=bold,color=color))

def rect(s,x,y,w,h,color):
    s['elements'].append(dict(kind='rect',x=x,y=y,w=w,h=h,color=color))

def imagen(s,nombre,x=55,y=164,w=1170,h=490):
    ruta=RAIZ/'sitio/figuras'/nombre
    ancho,alto=struct.unpack('>II',ruta.read_bytes()[16:24])
    escala=min(w/ancho,h/alto)
    s['elements'].append(dict(kind='image',path=str(ruta),x=x+(w-ancho*escala)/2,
                              y=y+(h-alto*escala)/2,w=ancho*escala,h=alto*escala,alt=s['title']))

def diapositiva(titulo,kicker='Resultados descriptivos',fuente='Fuente: CSV del proyecto, MTA. Sin identificación causal.'):
    s=dict(title=titulo,elements=[])
    rect(s,0,0,1280,9,AZUL)
    texto(s,kicker.upper(),50,28,1180,30,17,True,AZUL)
    texto(s,titulo,50,72,1180,102,40,True)
    texto(s,fuente,50,680,1120,28,14,False,'#526275')
    return s

def tarjetas(s,items,y=200):
    for i,(titulo,cuerpo) in enumerate(items):
        x=50+400*i
        rect(s,x,y,380,420,'#f0f5fa')
        rect(s,x,y,380,5,AZUL if i!=2 else NARANJA)
        texto(s,titulo,x+22,y+28,336,78,28,True)
        texto(s,cuerpo,x+22,y+120,336,270,26)

def perfiles_parciales():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator,FuncFormatter
    filas=leer('perfil_horario_vehiculo.csv')
    with plt.rc_context({'font.family':'Arial','text.color':TINTA,'axes.labelcolor':TINTA}):
        for indice,clases in enumerate([(1,2,3),(4,5,6)],1):
            fig,ejes=plt.subplots(1,3,figsize=(16,6.5))
            fig.subplots_adjust(left=.055,right=.98,bottom=.22,top=.78,wspace=.30)
            for ax,clase in zip(ejes,clases):
                grupo=[f for f in filas if int(f['clase_id'])==clase]
                ax.set_title(grupo[0]['vehiculo'],fontsize=18,fontweight='bold',pad=12)
                for tipo,color,estilo in [('Lunes a viernes',AZUL,'-'),('Fin de semana',NARANJA,'--')]:
                    serie=sorted((f for f in grupo if f['tipo_dia']==tipo),key=lambda f:int(f['hour_of_day']))
                    ax.plot([int(f['hour_of_day'])+.5 for f in serie],[float(f['promedio_entradas']) for f in serie],
                            color=color,linestyle=estilo,linewidth=2.5,label=tipo)
                for h,color in [(5,AZUL),(9,NARANJA),(21,'#526275')]:
                    ax.axvline(h,color=color,linestyle=':',linewidth=1)
                ax.set_xlim(0,24);ax.set_ylim(bottom=0)
                ax.set_xticks([0,5,9,15,21,24])
                ax.tick_params(labelsize=14,length=0)
                ax.yaxis.set_major_locator(MaxNLocator(nbins=4,integer=True))
                ax.yaxis.set_major_formatter(FuncFormatter(lambda v,pos:f'{v:,.0f}'))
                ax.set_xlabel('Hora local',fontsize=15);ax.set_ylabel('Entradas/h',fontsize=15)
                ax.grid(axis='y',color='#dce5ee',alpha=.8)
                for l in ax.spines.values(): l.set_visible(False)
            handles,labels=ejes[0].get_legend_handles_labels()
            fig.legend(handles,labels,loc='upper left',bbox_to_anchor=(.05,.94),ncol=2,frameon=False,fontsize=17)
            fig.text(.05,.08,'Escalas verticales propias, desde cero. Marcas: 05 L–V, 09 fin de semana, 21 fin de Peak.',fontsize=16)
            fig.savefig(RAIZ/f'sitio/figuras/presentacion_perfiles_{indice}.png',dpi=150)
            plt.close(fig)

def construir_diapos():
    a=json.loads((RAIZ/'analisis/resultados/auditoria.json').read_text(encoding='utf-8'))
    cambios=leer('cambios_por_vehiculo.csv')
    sensibilidad=leer('sensibilidad_dos_horas.csv')
    def cambio(tipo,frontera,ventana=1):
        f=next(f for f in (cambios if ventana==1 else sensibilidad) if f['clase_id']=='1' and f['tipo_dia']==tipo and f['cambio']==frontera)
        return f"{float(f['variacion_pct']):+.2f}%".replace('-','−')
    diapos=[]
    s=diapositiva('Peaje por congestión de Nueva York:\n¿cómo cambian las entradas?', 'Economía aplicada · Proyecto integrador',
                 'Diciembre de 2026 · Datos locales de MTA · Resultados descriptivos')
    texto(s,'Del día completo a las fronteras de tarifa,\npor vehículo, cruce y tipo de día.',58,260,1140,120,35)
    tarjetas(s,[('La pregunta','¿Qué cambia al comenzar y terminar Peak?'),('La evidencia','Perfiles horarios y comparaciones de las mismas fechas.'),('El límite','Los conteos no identifican el efecto causal ni el peaje óptimo.')],y=420)
    for e in s['elements']:
        if e['kind']=='rect' and e['y']==420 and e['h']==420:e['h']=190
        if e['kind']=='text' and e['y']==448:e['size']=25;e['h']=42
        if e['kind']=='text' and e['y']==540:e['y']=500;e['h']=100;e['size']=23
    texto(s,'Isaac Lucio Acosta Estrada',58,632,1140,30,20)
    diapos.append(s)
    s=diapositiva('Qué mide la MTA y qué contiene la muestra','Datos y fuente',
                 'MTA: MTA Congestion Relief Zone Vehicle Entries: Beginning 2025 · data.ny.gov/d/t6yz-b64h')
    tarjetas(s,[('La fuente','Metropolitan Transportation Authority (MTA). Entradas a la zona de cobro por fecha, hora, cruce y clase.'),
                ('La cobertura',f"{a['filas']:,} registros.\n{a['dias']} fechas: 5 ene 2025 a 21 nov 2026.\n12 cruces y 6 clases."),
                ('La muestra principal',f"{a['dias_completos']} días completos.\n490 de lunes a viernes y 194 de fin de semana.\nSe excluyen dos días de 23 horas.")])
    diapos.append(s)
    s=diapositiva('Entradas no significa vehículos únicos ni pagos','Cómo interpretar los datos')
    tarjetas(s,[('Unidad de registro','Una combinación de fecha, hora local, cruce y clase. El resultado es crz_entries.'),
                ('Qué queda separado','Las entradas por vías excluidas no se suman a la zona de cobro. Los conteos pueden incluir entradas repetidas.'),
                ('Qué no observamos','Pagos individuales, velocidades, tiempos de viaje, ingresos de usuarios o daño externo. No hay un periodo previo al cobro.')])
    diapos.append(s)
    s=diapositiva('El horario es una frontera tarifaria, no el pago individual','Diseño del peaje',
                 'MTA: mta.info/fares-tolls/tolls/congestion-relief-zone/about y /taxi-fhv-tolls')
    tarjetas(s,[('Peak','Lunes a viernes:\n05:00–21:00.\nFin de semana:\n09:00–21:00.\nL–V incluye festivos.'),
                ('Autos','Tarifa publicada con E-ZPass: 9 USD en Peak y 2.25 USD en Overnight. Cobro una vez al día; hay créditos, descuentos y exenciones.'),
                ('Taxis y FHV','El régimen inscrito cobra por viaje y mantiene el cargo entre franjas. Su perfil aporta contexto, sin ser automáticamente un control causal.')])
    diapos.append(s)
    s=diapositiva('Por qué el peaje se relaciona con las externalidades','Modelo económico',
                 'Modelo del curso: Externalidades, parte II, Diego Canales (23/11/2026).')
    tarjetas(s,[('Costo privado','El conductor compara el beneficio del viaje con su tiempo, combustible y peaje.'),
                ('Costo externo','Un viaje adicional puede retrasar a otros. Esas demoras se suman al costo privado para formar el costo social.'),
                ('Pigou','El impuesto ideal iguala el daño marginal externo en el óptimo: t* = D′(Q*). Los conteos no permiten estimar ese daño ni comprobar la tarifa óptima.')])
    diapos.append(s)
    s=diapositiva('Cómo pasamos de registros a comparaciones','Método reproducible')
    tarjetas(s,[('1 · Perfil horario','Sumar entradas dentro de cada fecha y hora, manteniendo el grupo. Promediar fechas con igual peso.'),
                ('2 · Fronteras','Comparar la hora anterior y posterior al cambio dentro de las mismas fechas. Reportar niveles y diferencias, además de porcentajes.'),
                ('3 · Sensibilidad','Repetir con dos horas. Separar por año e incluir días de 23 horas como comprobaciones descriptivas. No se estima causalidad.')])
    diapos.append(s)
    s=diapositiva('Primera mirada: el día completo de los autos','Historia de los resultados')
    imagen(s,'entradas_autos_tres_horas_presentacion.png')
    diapos.append(s)
    s=diapositiva('Los perfiles difieren entre autos y camiones','Perfiles horarios')
    imagen(s,'presentacion_perfiles_1.png')
    diapos.append(s)
    s=diapositiva('Autobuses, motos y taxis añaden otros ritmos','Perfiles horarios')
    imagen(s,'presentacion_perfiles_2.png')
    diapos.append(s)
    s=diapositiva('En autos, el contexto horario cambia la lectura','Alrededor de Peak')
    imagen(s,'lectura_economica_autos.png')
    diapos.append(s)
    s=diapositiva('Entre semana, todas las clases suben al iniciar Peak','Comparación por vehículo')
    imagen(s,'comparacion_vehiculos_0.png')
    diapos.append(s)
    s=diapositiva('En fin de semana, los camiones muestran caídas','Comparación por vehículo')
    imagen(s,'comparacion_vehiculos_1.png')
    diapos.append(s)
    s=diapositiva('El agregado también oculta diferencias entre accesos','Cruces y composición')
    imagen(s,'cambios_autos_por_cruce.png')
    diapos.append(s)
    s=diapositiva('El signo nocturno de autos depende de la ventana','Sensibilidad')
    tarjetas(s,[('Una hora',f"Al terminar Peak:\nL–V: {cambio('Lunes a viernes','Fin Peak')}\nFin de semana: {cambio('Fin de semana','Fin Peak')}\n20:00–21:00 frente a 21:00–22:00."),
                ('Dos horas',f"L–V: {cambio('Lunes a viernes','Fin Peak',2)}\nFin de semana: {cambio('Fin de semana','Fin Peak',2)}\n19:00–21:00 frente a 21:00–23:00. Se comparan promedios por hora."),
                ('La implicación','La subida inmediata no se mantiene al ampliar la ventana. Importa distinguir el incentivo del precio de la evolución horaria habitual de la demanda.')])
    diapos.append(s)
    s=diapositiva('La síntesis: vehículo, día y frontera importan','Todos los resultados principales')
    imagen(s,'sintesis_analisis_vehiculos.png')
    diapos.append(s)
    s=diapositiva('Qué permite concluir el análisis','Conclusiones y límites',
                 'Conclusiones propuestas a partir de la evidencia descriptiva; la bitácora y defensa siguen siendo personales.')
    tarjetas(s,[('1 · Heterogeneidad','Los perfiles y signos cambian por clase, cruce y tipo de día. El total de autos representa solo una parte de esa historia.'),
                ('2 · Robustez','El resultado nocturno de autos cambia de signo entre una y dos horas. La interpretación debe mostrar esa sensibilidad.'),
                ('3 · Política pública','El peaje tiene una lógica correctiva de externalidades. Estos datos no identifican elasticidades, bienestar, recaudación o el peaje óptimo.')])
    diapos.append(s)
    for i,s in enumerate(diapos,1): texto(s,f'{i:02d} / {len(diapos):02d}',1170,681,65,25,14,False,'#526275')
    return diapos

def escribir_html(diapos,destino):
    secciones=[]
    for i,s in enumerate(diapos,1):
        piezas=[]
        for e in s['elements']:
            estilo=f'left:{e["x"]:.2f}px;top:{e["y"]:.2f}px;width:{e["w"]:.2f}px;height:{e["h"]:.2f}px;'
            if e['kind']=='rect': piezas.append(f'<div class="shape" style="{estilo}background:{e["color"]}"></div>')
            elif e['kind']=='text':
                piezas.append(f'<div class="shape texto" style="{estilo}font-size:{e["size"]}px;font-weight:{700 if e["bold"] else 400};color:{e["color"]}">{html.escape(e["text"]).replace(chr(10),"<br>")}</div>')
            else:
                datos=base64.b64encode(Path(e['path']).read_bytes()).decode('ascii')
                piezas.append(f'<img class="shape" style="{estilo}" alt="{html.escape(e["alt"])}" src="data:image/png;base64,{datos}">')
        secciones.append(f'<section class="slide" id="slide-{i}" aria-label="{html.escape(s["title"])}">'+''.join(piezas)+'</section>')
    destino.write_text('''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Presentación · Congestión de Nueva York</title><style>*{box-sizing:border-box}body{margin:0;background:#dce5ee;font-family:Arial,sans-serif}.deck{width:1280px;margin:auto}.slide{width:1280px;height:720px;position:relative;overflow:hidden;background:white;margin:0 auto 20px;page-break-after:always}.slide:last-child{page-break-after:auto}.shape{position:absolute}.texto{line-height:1.1;white-space:normal;overflow:hidden}@page{size:1280px 720px;margin:0}@media print{body{background:white}.slide{margin:0}.deck{width:1280px}}@media screen and (max-width:1280px){.deck{zoom:calc(100vw / 1280px)}}</style></head><body><main class="deck">'''+''.join(secciones)+'</main></body></html>',encoding='utf-8')

def main():
    SALIDA.mkdir(exist_ok=True)
    perfiles_parciales()
    # Se convierte la figura SVG de tres horas a PNG con el mismo motor del sitio.
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch(channel='msedge',headless=True)
        pagina=b.new_page(viewport={'width':1120,'height':620},device_scale_factor=2)
        pagina.goto((RAIZ/'sitio/figuras/entradas_autos_tres_horas.svg').as_uri(),wait_until='load')
        pagina.locator('svg').screenshot(path=str(RAIZ/'sitio/figuras/entradas_autos_tres_horas_presentacion.png'))
        b.close()
    diapos=construir_diapos()
    escribir_pptx(diapos,SALIDA/'presentacion_congestion.pptx')
    escribir_html(diapos,SALIDA/'presentacion_congestion.html')
    guion=json.loads(json.dumps(diapos))
    for s in guion:
        for e in s['elements']:
            if e['kind']=='image': e['path']=Path(e['path']).relative_to(RAIZ).as_posix()
    (SALIDA/'guion_diapositivas.json').write_text(json.dumps(guion,ensure_ascii=False,indent=2),encoding='utf-8')
    with sync_playwright() as p:
        b=p.chromium.launch(channel='msedge',headless=True)
        pagina=b.new_page(viewport={'width':1280,'height':720})
        pagina.goto((SALIDA/'presentacion_congestion.html').as_uri(),wait_until='load')
        pagina.pdf(path=str(SALIDA/'presentacion_congestion.pdf'),print_background=True,prefer_css_page_size=True)
        b.close()
    destino=RAIZ/'sitio/descargas'
    destino.mkdir(exist_ok=True)
    for extension in ['pptx','pdf','html']:
        shutil.copy2(SALIDA/f'presentacion_congestion.{extension}',destino/f'presentacion_congestion.{extension}')
    (SALIDA/'LEEME.txt').write_text('PRESENTACION DEL PROYECTO\n16 diapositivas. PPTX editable, PDF y HTML autonomo.\nPara actualizar: primero python analisis/reproducir_perfiles.py; despues python presentacion/generar_presentacion.py.\nLos textos y las figuras salen de los resultados locales. No hay datos nuevos ni estimaciones causales.\nPPTX se genera con biblioteca estandar; PDF y captura de SVG usan Playwright/Edge disponibles en el entorno. No se instalan programas.\n',encoding='utf-8')
    print(json.dumps({'diapositivas':len(diapos),'pptx':str(SALIDA/'presentacion_congestion.pptx'),'pdf':str(SALIDA/'presentacion_congestion.pdf')},ensure_ascii=False))

if __name__=='__main__': main()
