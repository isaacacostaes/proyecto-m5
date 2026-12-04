"""Añade al sitio la comparación interanual del paquete autorizado."""
import csv
from html import escape
import shutil

def integrar_temporalidad(pagina, raiz):
    resultados = raiz / 'analisis/resultados'
    with (resultados / 'tendencia_temporal.csv').open(encoding='utf-8-sig', newline='') as f:
        filas = list(csv.DictReader(f))
    total = next(f for f in filas if f['dimension'] == 'Total')
    clases = [f for f in filas if f['dimension'] == 'Clase de vehículo']
    meses = [f for f in filas if f['dimension'] == 'Mes']
    cambio = float(total['cambio_pct'])
    antes, despues = (float(total[f'entradas_dia_{anio}']) for anio in (2025, 2026))
    direccion = 'disminuyeron' if cambio < 0 else 'aumentaron'
    pie = 'Los datos empiezan el primer día del cobro: no miden cuánto redujo el peaje el tránsito, solo cómo cambió del primer al segundo año.'
    tabla = '<div class="tabla" role="region" tabindex="0" aria-label="Comparación interanual por clase"><table><caption>5 de enero–21 de noviembre en ambos años · Entradas promedio por día</caption><thead><tr><th scope="col">Grupo</th><th scope="col">2025</th><th scope="col">2026</th><th scope="col">Cambio</th></tr></thead><tbody>'
    for fila in [total, *clases]:
        tabla += f'<tr><th scope="row">{escape(fila["grupo"])}</th><td>{float(fila["entradas_dia_2025"]):,.0f}</td><td>{float(fila["entradas_dia_2026"]):,.0f}</td><td>{float(fila["cambio_pct"]):+.2f}%</td></tr>'
    tabla += '</tbody></table></div>'
    seccion = f'''<section id="temporalidad"><h2>Cambio en el tiempo: 2025 frente a 2026</h2>
<p>Comparando del <strong>5 de enero al 21 de noviembre en ambos años</strong>, las entradas promedio por día {direccion} <strong>{abs(cambio):.2f}%</strong>: de {antes:,.0f} en 2025 a {despues:,.0f} en 2026. Cada año aporta 320 días completos. Es una comparación de la misma ventana calendario, sin ajustar por clima, festivos o composición de tipos de día.</p>
<figure class="temporalidad-figura"><div class="deslizar" role="region" tabindex="0" aria-label="Comparación mensual de 2025 y 2026, con desplazamiento horizontal"><img src="figuras/tendencia_temporal.svg" width="1600" height="900" alt="Las entradas promedio por día caen 3.99% entre las mismas fechas de 2025 y 2026; autos caen 7.37% y taxis y FHV suben 1.47%."></div><figcaption>{pie}</figcaption></figure>
<p><a href="figuras/tendencia_temporal.png" download>Descargar comparación interanual (PNG)</a> · <a href="figuras/tendencia_temporal.svg" download>Versión vectorial (SVG)</a> · <a href="datos/tendencia_temporal.csv" download>Tabla completa (CSV)</a></p>
{tabla}
<h3>Qué meses están por encima o por debajo del promedio</h3>
<p>Cada celda compara el promedio diario de un mes con el promedio de esa misma clase en los 684 días completos. Cero representa el promedio del periodo; los colores muestran desviaciones porcentuales. Este mapa describe variación mensual: con menos de dos años, no separa estacionalidad de tendencia.</p>
<figure class="temporalidad-figura"><div class="deslizar" role="region" tabindex="0" aria-label="Variación mensual por clase, con desplazamiento horizontal"><img src="figuras/estacionalidad.svg" width="1600" height="840" alt="Mapa de diferencias porcentuales de cada mes respecto al promedio de cada clase; incluye las seis clases y el total entre enero de 2025 y noviembre de 2026."></div><figcaption>La comparación usa como referencia el promedio diario de cada clase en todo el periodo. Enero de 2025 y noviembre de 2026 tienen cobertura parcial.</figcaption></figure>
<p><a href="figuras/estacionalidad.png" download>Descargar variación mensual (PNG)</a> · <a href="figuras/estacionalidad.svg" download>Versión vectorial (SVG)</a> · <a href="datos/estacionalidad_por_clase.csv" download>Tabla mensual (CSV)</a></p>
<details class="detalle"><summary>Complemento: serie mensual completa y comparación entre extremos</summary>
<p>La serie continua conserva los 23 meses disponibles. Comparar enero de 2025 con noviembre de 2026 produce +3.85% en el total; comparar las mismas fechas de ambos años produce −3.99%. Las preguntas y periodos son distintos. La comparación interanual evita enfrentar dos meses de distinta temporada, aunque no elimina otras diferencias entre años.</p>
<figure class="temporalidad-figura"><div class="deslizar" role="region" tabindex="0" aria-label="Serie mensual continua del total"><img src="figuras/temporalidad_mensual_total.svg" width="1200" height="600" alt="Serie mensual continua del promedio diario total, con enero de 2025 y noviembre de 2026 señalados como meses parciales."></div><figcaption>Promedio de los días completos incluidos en cada mes, con igual peso por fecha.</figcaption></figure>
<figure class="temporalidad-figura"><div class="deslizar" role="region" tabindex="0" aria-label="Serie mensual de las seis clases"><img src="figuras/temporalidad_mensual_vehiculos.svg" width="1300" height="1300" alt="Seis paneles de evolución mensual por clase, cada uno con su propia escala vertical desde cero."></div><figcaption>Los paneles permiten seguir la evolución de cada clase; sus escalas verticales son distintas.</figcaption></figure>
<p><a href="datos/temporalidad_mensual.csv" download>Promedios mensuales (CSV)</a> · <a href="datos/comparacion_temporalidad.csv" download>Comparación de extremos (CSV)</a></p></details>
<details class="detalle"><summary>Método y reproducción de las nuevas figuras</summary><p>Se suman las entradas a la zona (<code>crz_entries</code>) por fecha y grupo, y después se promedian fechas con igual peso. Se excluyen las vías fuera del cobro y los dos días de 23 horas. La comparación interanual restringe ambos años al 5 de enero–21 de noviembre; cada año conserva 320 fechas. En los paneles mensuales de esa figura, enero comienza el día 5 y noviembre termina el día 21 en ambos años. Los días excluidos por cambio horario caen en fechas diferentes de marzo.</p><p>La variación mensual usa los 684 días completos y divide el promedio de cada mes entre el promedio de su clase en todas las fechas, ponderado por días. <code>python analisis/reproducir_perfiles.py</code> ejecuta <code>tendencia_temporal.py</code> y <code>estacionalidad.py</code> antes de construir el sitio.</p></details>
</section>'''
    marca = '<section id="evaluacion">'
    assert pagina.count(marca) == 1
    pagina = pagina.replace(marca, seccion + marca, 1)
    pagina = pagina.replace('<a href="#evaluacion">Evaluación</a>', '<a href="#temporalidad">Cambio en el tiempo</a><a href="#evaluacion">Evaluación</a>', 1)
    pagina = pagina.replace('Versión de cinco diapositivas: contexto y modelo, composición de los datos MTA, historia de los resultados, síntesis y mapa de cruces.', 'Versión de seis diapositivas: contexto y modelo, datos MTA, tarifas por clase, historia de los resultados, síntesis y mapa de cruces.')
    pagina = pagina.replace('(5 diapositivas)', '(6 diapositivas)')
    pagina = pagina.replace('La separación por año usa coberturas calendario distintas;', 'Las tablas horarias por año usan coberturas calendario distintas; la sección de cambio en el tiempo restringe ambos años a la misma ventana del calendario;')
    estilos = '.temporalidad-figura{margin:1.5rem 0;background:white;border:1px solid var(--borde);border-radius:16px;overflow:hidden}.temporalidad-figura .deslizar{overflow-x:auto}.temporalidad-figura img{display:block;width:100%;height:auto;min-width:1100px}.temporalidad-figura figcaption{padding:1rem 1.5rem}'
    pagina = pagina.replace('</style>', estilos + '\n</style>', 1)
    for nombre in ('tendencia_temporal.csv', 'estacionalidad_por_clase.csv'):
        shutil.copyfile(resultados / nombre, raiz / 'sitio/datos' / nombre)
    return pagina
