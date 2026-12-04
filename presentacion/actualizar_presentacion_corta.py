"""Añade el nombre confirmado sin rehacer las cuatro diapositivas recibidas."""
from pathlib import Path
import io
import shutil
import sys
import zipfile
import xml.etree.ElementTree as ET
from pypdf import PdfReader,PdfWriter
from pypdf.generic import DictionaryObject,NameObject,DecodedStreamObject

RAIZ=Path(__file__).resolve().parents[1]
AUTOR='Isaac Lucio Acosta Estrada'
P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'

def main():
    carpeta=RAIZ/'presentacion/corta'
    pptx=carpeta/'presentacion_congestion_corta.pptx'
    with zipfile.ZipFile(pptx) as z: archivos={n:z.read(n) for n in z.namelist()}
    ET.register_namespace('p',P);ET.register_namespace('a',A);ET.register_namespace('r',R)
    slide=ET.fromstring(archivos['ppt/slides/slide1.xml'])
    if AUTOR not in ''.join(slide.itertext()):
        sys.path.insert(0,str(RAIZ/'presentacion'))
        from ooxml_presentacion import texto
        arbol=slide.find(f'{{{P}}}cSld/{{{P}}}spTree')
        ids=[int(e.attrib['id']) for e in slide.iter(f'{{{P}}}cNvPr')]
        bloque=texto(dict(text=AUTOR,x=50,y=640,w=1120,h=28,size=20,bold=False,color='#172d43'),max(ids)+1)
        nodo=ET.fromstring(f'<root xmlns:p="{P}" xmlns:a="{A}" xmlns:r="{R}">{bloque}</root>')[0]
        arbol.append(nodo)
        archivos['ppt/slides/slide1.xml']=ET.tostring(slide,encoding='utf-8',xml_declaration=True)
    if 'docProps/core.xml' in archivos:
        core=ET.fromstring(archivos['docProps/core.xml'])
        ns='http://purl.org/dc/elements/1.1/'
        autor=core.find(f'{{{ns}}}creator')
        if autor is None:autor=ET.SubElement(core,f'{{{ns}}}creator')
        autor.text=AUTOR
        archivos['docProps/core.xml']=ET.tostring(core,encoding='utf-8',xml_declaration=True)
    with zipfile.ZipFile(pptx,'w',zipfile.ZIP_DEFLATED) as z:
        for nombre,datos in archivos.items():z.writestr(nombre,datos)
    pdf=carpeta/'presentacion_congestion_corta.pdf'
    reader=PdfReader(io.BytesIO(pdf.read_bytes()))
    assert len(reader.pages)==4
    if AUTOR not in reader.pages[0].extract_text():
        p=reader.pages[0]
        overlay=PdfWriter();pagina=overlay.add_blank_page(width=float(p.mediabox.width),height=float(p.mediabox.height))
        fuente=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')})
        pagina[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/FNombre'):fuente})})
        escala=float(p.mediabox.width)/1280
        flujo=DecodedStreamObject()
        flujo.set_data(f'q BT /FNombre {20*escala:.3f} Tf 0.09 0.18 0.26 rg {50*escala:.3f} {float(p.mediabox.height)-655*escala:.3f} Td ({AUTOR}) Tj ET Q'.encode('ascii'))
        pagina[NameObject('/Contents')]=flujo
        p.merge_page(pagina)
    writer=PdfWriter()
    for pagina in reader.pages:writer.add_page(pagina)
    writer.add_metadata({'/Author':AUTOR,'/Title':'Cargo por congestion de Nueva York - Presentacion corta'})
    with pdf.open('wb') as f:writer.write(f)
    for ext in ['pptx','pdf']:
        shutil.copy2(carpeta/f'presentacion_congestion_corta.{ext}',RAIZ/f'sitio/descargas/presentacion_congestion_corta.{ext}')
    print('Presentacion corta: 4 diapositivas. Autor:',AUTOR)

if __name__=='__main__':main()
