"""Escribe un PPTX editable a partir de formas y textos, sin paquetes externos."""
from pathlib import Path
import zipfile
from xml.sax.saxutils import escape

P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
REL='http://schemas.openxmlformats.org/package/2006/relationships'
CT='http://schemas.openxmlformats.org/package/2006/content-types'

def relacion(elementos):
    return '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="'+REL+'">'+''.join(
        f'<Relationship Id="{i}" Type="{R}/{t}" Target="{escape(r)}"/>' for i,t,r in elementos)+'</Relationships>'

def grupo():
    return '<p:nvGrpSpPr><p:cNvPr id="1" name="Grupo"/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'

def transformacion(e):
    return '<a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'%tuple(round(e[k]*9525) for k in ['x','y','w','h'])

def texto(e,n):
    color=e.get('color','#172d43').lstrip('#')
    size=round(e.get('size',28)*75)
    parrafos=[]
    for linea in e['text'].split('\n'):
        parrafos.append(f'<a:p><a:pPr algn="{e.get("align","l")}"><a:lnSpc><a:spcPct val="110000"/></a:lnSpc></a:pPr><a:r><a:rPr lang="es-MX" sz="{size}" b="{int(e.get("bold",False))}"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill><a:latin typeface="Arial"/></a:rPr><a:t xml:space="preserve">{escape(linea)}</a:t></a:r><a:endParaRPr lang="es-MX" sz="{size}"/></a:p>')
    return f'<p:sp><p:nvSpPr><p:cNvPr id="{n}" name="Texto {n}" descr="{escape(e["text"][:150])}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr>{transformacion(e)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln><a:noFill/></a:ln></p:spPr><p:txBody><a:bodyPr wrap="square" lIns="0" tIns="0" rIns="0" bIns="0" anchor="t"/><a:lstStyle/>{"".join(parrafos)}</p:txBody></p:sp>'

def rectangulo(e,n):
    return f'<p:sp><p:nvSpPr><p:cNvPr id="{n}" name="Fondo {n}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr>{transformacion(e)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:solidFill><a:srgbClr val="{e["color"].lstrip("#")}"/></a:solidFill><a:ln><a:noFill/></a:ln></p:spPr></p:sp>'

def imagen(e,n,rid):
    return f'<p:pic><p:nvPicPr><p:cNvPr id="{n}" name="Figura {n}" descr="{escape(e.get("alt","Grafica del proyecto"))}"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr><p:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill><p:spPr>{transformacion(e)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>'

def escribir_pptx(diapos,destino):
    archivos={}
    def poner(ruta,contenido): archivos[ruta]=contenido.encode('utf-8') if isinstance(contenido,str) else contenido
    encabezado='<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    n=len(diapos)
    poner('_rels/.rels',relacion([('rId1','officeDocument','ppt/presentation.xml')]))
    poner('ppt/presentation.xml',encabezado+f'<p:presentation xmlns:p="{P}" xmlns:a="{A}" xmlns:r="{R}"><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst><p:sldIdLst>'+''.join(f'<p:sldId id="{256+i}" r:id="rId{i+2}"/>' for i in range(n))+'</p:sldIdLst><p:sldSz cx="12192000" cy="6858000"/><p:notesSz cx="6858000" cy="9144000"/><p:defaultTextStyle/></p:presentation>')
    poner('ppt/_rels/presentation.xml.rels',relacion([('rId1','slideMaster','slideMasters/slideMaster1.xml')]+[(f'rId{i+2}','slide',f'slides/slide{i+1}.xml') for i in range(n)]))
    poner('ppt/slideMasters/slideMaster1.xml',encabezado+f'<p:sldMaster xmlns:p="{P}" xmlns:a="{A}" xmlns:r="{R}"><p:cSld><p:spTree>{grupo()}</p:spTree></p:cSld><p:clrMap accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" bg1="lt1" bg2="lt2" folHlink="folHlink" hlink="hlink" tx1="dk1" tx2="dk2"/><p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst><p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles></p:sldMaster>')
    poner('ppt/slideMasters/_rels/slideMaster1.xml.rels',relacion([('rId1','slideLayout','../slideLayouts/slideLayout1.xml'),('rId2','theme','../theme/theme1.xml')]))
    poner('ppt/slideLayouts/slideLayout1.xml',encabezado+f'<p:sldLayout xmlns:p="{P}" xmlns:a="{A}" xmlns:r="{R}" type="blank" preserve="1"><p:cSld name="Blank"><p:spTree>{grupo()}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>')
    poner('ppt/slideLayouts/_rels/slideLayout1.xml.rels',relacion([('rId1','slideMaster','../slideMasters/slideMaster1.xml')]))
    colores={'dk1':'172D43','lt1':'FFFFFF','dk2':'40546A','lt2':'F2F6FA','accent1':'096BCE','accent2':'B14616','accent3':'6C7783','accent4':'526275','accent5':'DCE5EE','accent6':'EAF3FC','hlink':'096BCE','folHlink':'B14616'}
    esquema=''.join(f'<a:{k}><a:srgbClr val="{v}"/></a:{k}>' for k,v in colores.items())
    poner('ppt/theme/theme1.xml',encabezado+f'<a:theme xmlns:a="{A}" name="Congestion"><a:themeElements><a:clrScheme name="Congestion">{esquema}</a:clrScheme><a:fontScheme name="Arial"><a:majorFont><a:latin typeface="Arial"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont><a:minorFont><a:latin typeface="Arial"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont></a:fontScheme><a:fmtScheme name="Simple"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst><a:lnStyleLst>'+''.join('<a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:prstDash val="solid"/></a:ln>' for _ in range(3))+'</a:lnStyleLst><a:effectStyleLst>'+''.join('<a:effectStyle><a:effectLst/></a:effectStyle>' for _ in range(3))+'</a:effectStyleLst><a:bgFillStyleLst>'+''.join('<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>' for _ in range(3))+'</a:bgFillStyleLst></a:fmtScheme></a:themeElements></a:theme>')
    media={}
    for i,diapo in enumerate(diapos,1):
        elementos=[]
        rels=[('rId1','slideLayout','../slideLayouts/slideLayout1.xml')]
        for j,e in enumerate(diapo['elements'],2):
            if e['kind']=='text': elementos.append(texto(e,j))
            elif e['kind']=='rect': elementos.append(rectangulo(e,j))
            else:
                ruta=Path(e['path'])
                if str(ruta) not in media:
                    nombre=f'image{len(media)+1}.png'
                    media[str(ruta)]=nombre
                    poner('ppt/media/'+nombre,ruta.read_bytes())
                rid=f'rId{len(rels)+1}'
                rels.append((rid,'image','../media/'+media[str(ruta)]))
                elementos.append(imagen(e,j,rid))
        poner(f'ppt/slides/slide{i}.xml',encabezado+f'<p:sld xmlns:p="{P}" xmlns:a="{A}" xmlns:r="{R}"><p:cSld name="{escape(diapo["title"])}"><p:bg><p:bgPr><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill><a:effectLst/></p:bgPr></p:bg><p:spTree>{grupo()}{"".join(elementos)}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>')
        poner(f'ppt/slides/_rels/slide{i}.xml.rels',relacion(rels))
    overrides=[('/ppt/presentation.xml','presentationml.presentation.main'),('/ppt/slideMasters/slideMaster1.xml','presentationml.slideMaster'),('/ppt/slideLayouts/slideLayout1.xml','presentationml.slideLayout'),('/ppt/theme/theme1.xml','theme')]+[(f'/ppt/slides/slide{i}.xml','presentationml.slide') for i in range(1,n+1)]
    poner('[Content_Types].xml',encabezado+f'<Types xmlns="{CT}"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>'+''.join(f'<Override PartName="{r}" ContentType="application/vnd.openxmlformats-officedocument.{t}+xml"/>' for r,t in overrides)+'</Types>')
    with zipfile.ZipFile(destino,'w',zipfile.ZIP_DEFLATED) as z:
        for ruta,contenido in archivos.items(): z.writestr(ruta,contenido)
