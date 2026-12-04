"""Genera la figura SVG y la pagina estatica con los resultados reproducibles."""
import csv
from html import escape
from pathlib import Path
import shutil
from perfiles_economicos import integrar_perfiles
from grafica_explicativa import insertar_grafica
from comparar_vehiculos import integrar_comparacion_vehiculos
from ordenar_historia import integrar_orden
from integrar_paquete import finalizar_pagina
from integrar_composicion_mapa import enriquecer_pagina
from integrar_temporalidad import integrar_temporalidad

RAIZ = Path(__file__).resolve().parents[1]


def numero(valor):
    return f"{float(valor):,.0f}"


def porcentaje(valor):
    return "Base inicial" if valor == "" else f"{float(valor):+.2f}%"


def main():
    origen = RAIZ / "analisis/resultados/entradas_autos_tres_horas.csv"
    with origen.open(encoding="utf-8-sig", newline="") as archivo:
        filas = list(csv.DictReader(archivo))
    grupos = [[f for f in filas if f["tipo_dia"] == tipo]
              for tipo in ("Lunes a viernes", "Fin de semana")]
    assert all(len(grupo) == 8 for grupo in grupos)
    dias = [int(grupo[0]["dias"]) for grupo in grupos]
    sitio = RAIZ / "sitio"
    (sitio / "figuras").mkdir(exist_ok=True)
    (sitio / "datos").mkdir(exist_ok=True)
    shutil.copyfile(origen, sitio / "datos/entradas_autos_tres_horas.csv")

    # El eje Y tiene el mismo origen y escala para ambas series.
    colores = ["#0039a6", "#c2410c"]
    xs = [125 + i * 125 for i in range(8)]
    def y(valor):
        return 470 - float(valor) / 60000 * 330
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 620" role="img" aria-labelledby="titulo descripcion">',
           '<title id="titulo">Entradas promedio de autos por bloque de tres horas</title>',
           '<desc id="descripcion">Dos series comparan lunes a viernes y fines de semana. La tabla de la pagina proporciona todos los valores. Eje vertical: entradas por bloque de tres horas. Eje horizontal: hora local de Nueva York.</desc>',
           '<rect width="1120" height="620" fill="#fff" rx="18"/>',
           '<g font-family="Arial, sans-serif" fill="#263b51">',
           '<text x="52" y="45" font-size="25" font-weight="bold">El tráfico cambia a lo largo del día</text>',
           '<text x="52" y="76" font-size="17">Autos, pickups y vans · Entradas promedio por bloque de tres horas</text>']
    for idx, (color, etiqueta) in enumerate(zip(colores, ("Lunes a viernes", "Fin de semana"))):
        x = 60 + idx * 290
        svg += [f'<line x1="{x}" x2="{x + 30}" y1="109" y2="109" stroke="{color}" stroke-width="4"/>',
                f'<text x="{x + 40}" y="115" font-size="18">{etiqueta}</text>']
    for valor in range(0, 60001, 10000):
        alto = y(valor)
        svg += [f'<line x1="105" x2="1030" y1="{alto}" y2="{alto}" stroke="#dce5ee"/>',
                f'<text x="90" y="{alto + 6}" text-anchor="end" font-size="16">{valor // 1000} mil</text>']
    for grupo, color in zip(grupos, colores):
        puntos = " ".join(f'{x},{y(f["promedio_entradas_bloque"]):.2f}' for x, f in zip(xs, grupo))
        estilo = ' stroke-dasharray="10 5"' if grupo[0]["tipo_dia"] == "Fin de semana" else ""
        svg.append(f'<polyline points="{puntos}" fill="none" stroke="{color}" stroke-width="4"{estilo}/>')
        for x, fila in zip(xs, grupo):
            valor = fila["promedio_entradas_bloque"]
            etiqueta = escape(f'{fila["tipo_dia"]}, {fila["horario"]}: {numero(valor)} entradas')
            svg.append(f'<circle cx="{x}" cy="{y(valor):.2f}" r="6" fill="{color}" stroke="white" stroke-width="2"><title>{etiqueta}</title></circle>')
    for x, fila in zip(xs, grupos[0]):
        svg.append(f'<text x="{x}" y="505" text-anchor="middle" font-size="15">{fila["horario"]}</text>')
    svg += ['<text x="560" y="546" text-anchor="middle" font-size="18">Bloque horario · Hora local de Nueva York</text>',
            f'<text x="52" y="585" font-size="16">Muestra: {sum(dias)} días completos. Fuente: CSV originales del proyecto, MTA.</text>', '</g></svg>']
    (sitio / "figuras/entradas_autos_tres_horas.svg").write_text("\n".join(svg), encoding="utf-8")

    renglones = []
    for semana, fin in zip(*grupos):
        celdas = []
        for fila in (semana, fin):
            cambio = fila["cambio_porcentual"]
            clase = "sube" if cambio and float(cambio) > 0 else "baja" if cambio else "base"
            celdas.append(f'<td>{numero(fila["promedio_entradas_bloque"])}</td><td class="{clase}">{porcentaje(cambio)}</td>')
        renglones.append(f'<tr><th scope="row">{semana["horario"]}</th>{"".join(celdas)}</tr>')
    semana, fin = grupos
    pico_semana = max(semana, key=lambda f: float(f["promedio_entradas_bloque"]))
    pico_fin = max(fin, key=lambda f: float(f["promedio_entradas_bloque"]))
    pagina = '''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Un análisis descriptivo del tráfico en la zona de cobro de Nueva York: modelo económico, datos, gráfica y cambios por bloques de tres horas.">
<title>Congestión en Nueva York | Horarios, entradas y peaje</title>
<style>
:root{--tinta:#172d43;--azul:#0039a6;--naranja:#c2410c;--borde:#dce5ee;--fondo:#f2f6fa}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:1rem}body{margin:0;color:var(--tinta);background:var(--fondo);font:18px/1.7 system-ui,-apple-system,"Segoe UI",sans-serif}a{color:#085fae;text-underline-offset:4px}a:focus-visible{outline:3px solid #c2410c;outline-offset:5px}header{background:#132e49;color:white;padding:5rem max(1.25rem,calc((100vw - 1120px)/2)) 3rem}header p{max-width:760px;color:#d8e7f5}h1{font-size:clamp(2.25rem,5vw,4rem);line-height:1.1;max-width:950px;letter-spacing:-.04em;margin:.7rem 0 1.5rem}h2{font-size:clamp(1.65rem,3vw,2.15rem);line-height:1.25;letter-spacing:-.025em}h3{font-size:1.15rem;line-height:1.4}p{margin:.8rem 0 1.2rem}.etiqueta{font-size:.9rem;letter-spacing:.12em;text-transform:uppercase;font-weight:700}nav{display:flex;gap:1rem 1.5rem;flex-wrap:wrap;margin-top:2rem}nav a{color:white;font-size:1rem}main,footer{max-width:1160px;margin:auto;padding:0 1.25rem}section{margin:3.5rem 0}.intro{max-width:820px}.tarjetas{display:grid;grid-template-columns:repeat(3,1fr);gap:1rem}.tarjeta{background:white;border:1px solid var(--borde);border-radius:14px;padding:1.5rem}.dato{font-size:2.5rem;line-height:1.2;font-weight:750;display:block}.tarjeta p{font-size:1rem;margin-bottom:0}.grafica{background:white;border:1px solid var(--borde);border-radius:18px;padding:1rem;margin:1.5rem 0}.grafica img{display:block;width:100%;height:auto}figcaption{font-size:1rem;padding:.5rem 1rem;color:#40546a}.dos{display:grid;grid-template-columns:1fr 1fr;gap:1.2rem}.lectura{background:white;border-left:4px solid var(--azul);padding:1rem 1.5rem;border-radius:0 12px 12px 0}.lectura.fin{border-color:var(--naranja)}.aviso{background:#e2edf8;border-radius:12px;padding:1.3rem 1.5rem}.tabla{overflow:auto;background:white;border:1px solid var(--borde);border-radius:14px}table{border-collapse:collapse;width:100%;font-size:1rem;min-width:710px;font-variant-numeric:tabular-nums}caption{text-align:left;padding:1rem;font-weight:650}th,td{padding:.85rem 1rem;border-bottom:1px solid var(--borde);text-align:right;white-space:nowrap}thead{background:#eaf0f6}th:first-child{text-align:left}.sube{color:#075ca7;font-weight:700}.baja{color:#9d3b12;font-weight:700}.base{color:#516276}code{font-size:.95rem;background:#e4ecf3;padding:.15rem .4rem;border-radius:4px}.pasos li{padding-left:.3rem;margin:.65rem 0}.fuentes li{margin:.6rem 0}footer{border-top:1px solid var(--borde);padding-top:1.8rem;padding-bottom:2.5rem;font-size:.95rem}.pendiente{color:#526275;font-size:1rem}.formula{font-weight:650;font-size:1rem}@media(max-width:700px){header{padding-top:3rem}.tarjetas,.dos{grid-template-columns:1fr}.tarjeta{padding:1.2rem}section{margin:2.5rem 0}.grafica{padding:.25rem}figcaption{padding:.75rem}.grafica .deslizar{overflow-x:auto}.grafica img{min-width:760px}.dato{font-size:2rem}}@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
</style>
</head>
<body>
<header>
<div class="etiqueta">Economía aplicada · Proyecto integrador · Diciembre de 2026</div>
<h1>¿Cómo cambia el tráfico a lo largo del día en la zona de cobro de Nueva York?</h1>
<p>Una mirada al cargo por congestión desde la teoría de externalidades y las entradas observadas de vehículos. Aquí puedes recorrer la pregunta, el método y los resultados por bloques de tres horas.</p>
<nav aria-label="Contenido"><a href="#pregunta">La pregunta</a><a href="#modelo">Modelo económico</a><a href="#grafica">Gráfica y resultados</a><a href="#metodo">Datos y método</a><a href="#limites">Limitaciones</a></nav>
</header>
<main>
<section id="pregunta">
<div class="intro"><h2>La pregunta del proyecto</h2>
<p>¿Cómo cambian las entradas horarias a la zona de cobro al comenzar y terminar el horario de tarifa alta, según el vehículo, el cruce y el tipo de día?</p>
<p>El análisis general compara ventanas alrededor de los cambios de tarifa. Esta visualización complementaria resume el día completo en bloques de tres horas para <strong>autos, pickups y vans</strong>, sumando los puntos de entrada. Permite observar cuándo sube y baja el flujo y cómo difieren los días entre semana de los fines de semana.</p></div>
<div class="tarjetas"><div class="tarjeta"><span class="dato">@DIAS@</span><p>Días completos: @SEMANA@ de lunes a viernes y @FIN@ de fin de semana.</p></div><div class="tarjeta"><span class="dato">@BLOQUES@ bloques</span><p>Intervalos de tres horas que cubren las 24 horas del día.</p></div><div class="tarjeta"><span class="dato">@GRUPOS@ perfiles</span><p>Comparación entre semana y fin de semana, con el mismo peso para cada fecha.</p></div></div>
</section>
<section id="modelo"><h2>¿Por qué cobrar por congestión?</h2>
<div class="dos"><article class="tarjeta"><h3>El costo privado y el costo para los demás</h3><p>Al decidir si viaja, un conductor considera su tiempo, combustible y peaje. Su entrada también puede generar demoras a otros usuarios. Esa demora sobre terceros es una <strong>externalidad negativa</strong>: parte del costo social del viaje queda fuera de su decisión individual.</p></article><article class="tarjeta"><h3>La lógica del impuesto pigouviano</h3><p>El peaje busca que los usuarios incorporen ese costo al decidir si viajar, a qué hora, por qué ruta o en qué transporte. En el modelo, el impuesto óptimo iguala el daño marginal externo en el óptimo social. El proyecto no estima ese daño ni demuestra que la tarifa vigente sea la óptima.</p></article></div>
<p class="intro">La predicción del incentivo del precio, manteniendo lo demás constante, es menos entradas al iniciar la tarifa alta y más al terminarla. En los datos también cambia la demanda de viajes con la hora: las rutinas laborales y de ocio pueden producir movimientos distintos.</p>
<div class="aviso"><strong>Horarios de tarifa alta usados en el proyecto:</strong> lunes a viernes, de 05:00 a 21:00; sábados y domingos, de 09:00 a 21:00. Los bloques de la gráfica son una agrupación descriptiva y no coinciden necesariamente con esas fronteras.</div>
</section>
<section id="grafica"><h2>Las entradas, de madrugada a la noche</h2>
<p class="intro">Cada punto muestra el promedio diario de entradas en un bloque de tres horas. La línea azul corresponde a lunes a viernes y la naranja discontinua al fin de semana. El eje vertical mide <strong>entradas por bloque</strong>, no porcentajes ni vehículos únicos.</p>
<figure class="grafica"><div class="deslizar" role="region" aria-label="Gráfica de entradas; en pantallas pequeñas se puede desplazar horizontalmente" tabindex="0"><img src="figuras/entradas_autos_tres_horas.svg" width="1120" height="620" alt="Entradas promedio por bloques de tres horas. Entre semana el máximo está en @PICO_SEMANA@; en fin de semana, en @PICO_FIN@. Todos los valores aparecen en la tabla siguiente."></div><figcaption>La gráfica muestra que el perfil de entradas entre semana concentra su máximo antes que el perfil de fin de semana. En móvil, desliza la gráfica para recorrer las horas.</figcaption></figure>
<div class="dos"><article class="lectura"><h3>Entre semana: mayor flujo por la mañana</h3><p>El promedio pasa de @ANTES_SEMANA@ entradas entre 03:00 y 06:00 a @MANANA_SEMANA@ entre 06:00 y 09:00: un cambio de <strong>@CAMBIO_SEMANA@</strong>. El bloque de mayor flujo es @PICO_SEMANA@.</p></article><article class="lectura fin"><h3>Fin de semana: máximo más tarde</h3><p>El promedio más alto se observa entre @PICO_FIN@, con @MAX_FIN@ entradas. Entre 06:00 y 09:00 el aumento frente al bloque anterior es de <strong>@CAMBIO_FIN@</strong>; el flujo sigue aumentando en los bloques siguientes hasta el máximo.</p></article></div>
<p class="aviso"><strong>Cómo interpretar un aumento:</strong> un cambio de @CAMBIO_SEMANA@ significa que las entradas del bloque son aproximadamente @RAZON@ veces las del anterior. El porcentaje corresponde al flujo observado; no al aumento del impuesto ni a una estimación de su efecto.</p>
</section>
<section id="tabla"><h2>¿Cuánto aumenta o disminuye en cada bloque?</h2>
<p>Cada porcentaje se calcula frente al bloque inmediatamente anterior del mismo tipo de día. El signo positivo indica más entradas y el negativo, menos entradas. El primer bloque es la base inicial y no se compara con la noche del día anterior.</p>
<div class="tabla" role="region" aria-label="Tabla de resultados con desplazamiento horizontal" tabindex="0"><table><caption>Autos, pickups y vans · Promedios por bloque y cambio porcentual</caption><thead><tr><th scope="col">Horario</th><th scope="col">Entradas L–V</th><th scope="col">Cambio L–V</th><th scope="col">Entradas fin de semana</th><th scope="col">Cambio fin de semana</th></tr></thead><tbody>@FILAS@</tbody></table></div>
<p class="pendiente">Entradas redondeadas a unidades para facilitar la lectura. Los porcentajes se calculan antes de ese redondeo. Horas locales de Nueva York.</p>
<p><a href="datos/entradas_autos_tres_horas.csv" download>Descargar la tabla en CSV</a></p>
</section>
<section id="metodo"><h2>De los registros a la gráfica</h2>
<p class="intro">La fuente es el archivo horario de la MTA incluido en el repositorio. Su cobertura va del 5 de enero de 2025 al 21 de noviembre de 2026. La unidad de registro combina fecha, hora, cruce y clase de vehículo.</p>
<ol class="pasos"><li><strong>Seleccionar la muestra:</strong> conservar fechas con 24 horas y cobertura completa de cruces y clases. Se excluyen de esta comparación los dos días de 23 horas por el cambio de horario.</li><li><strong>Seleccionar el grupo:</strong> usar autos, pickups y vans; sumar las entradas a la zona de cobro en todos los cruces. Las entradas por vías excluidas quedan fuera de esta gráfica.</li><li><strong>Formar bloques:</strong> sumar las tres horas de cada intervalo dentro de cada fecha. Por ejemplo, 06:00–09:00 incluye las horas que comienzan a las 06:00, 07:00 y 08:00.</li><li><strong>Promediar las fechas:</strong> separar lunes a viernes —incluidos festivos— de sábados y domingos. Cada fecha tiene el mismo peso.</li><li><strong>Comparar:</strong> calcular el cambio entre los promedios de dos bloques consecutivos. No es el promedio de los porcentajes diarios.</li></ol>
<p class="formula">Cambio (%) = 100 × (promedio del bloque actual / promedio del bloque anterior − 1).</p>
<details><summary>Ver cómo se reproduce</summary><p>Desde la raíz del repositorio: <code>python analisis/tabla_tres_horas.py</code> genera la tabla desde los CSV originales; después, <code>python analisis/construir_sitio_congestion.py</code> genera esta página, la figura y la copia descargable de los resultados. Ambos scripts usan la biblioteca estándar de Python.</p></details>
</section>
<section id="limites"><h2>Qué permite explicar este análisis</h2>
<p>Permite describir diferencias de entradas entre horarios y tipos de día. Para atribuir un cambio al peaje se necesitaría estimar qué habría ocurrido sin él. Esta comparación no dispone de ese contrafactual ni de un periodo anterior al programa.</p>
<ul><li>La hora, las rutinas laborales, el ocio, el clima y la estacionalidad pueden influir en el tráfico.</li><li>Las entradas no equivalen a vehículos únicos ni permiten calcular recaudación.</li><li>No se observan pagos individuales, velocidades o costos externos; no se estima elasticidad, bienestar ni peaje óptimo.</li><li>La agrupación de tres horas puede ocultar ajustes alrededor del cambio de tarifa. No sustituye las comparaciones de una y dos horas del análisis principal.</li><li>Esta figura se limita a autos, pickups y vans. No resume la respuesta de camiones, autobuses, motocicletas o taxis/FHV.</li></ul>
</section>
<section id="conclusiones"><h2>Conclusiones del autor</h2>
<p>Cada conductor que entra a Manhattan toma en cuenta su propio costo, pero no el costo social que genera: su viaje aumenta la congestión y retrasa a los demás. Esa externalidad negativa es la que el cargo por congestión busca corregir.</p>

<p>Entre semana, las entradas de autos, pickups y vans alcanzan su máximo a las 8:00, tres horas después de que inicia la tarifa alta. Los taxis y FHV, la segunda clase con más entradas, llegan a su máximo más tarde, entre las 19:00 y las 20:00. Al iniciar la tarifa alta, el mayor aumento porcentual corresponde a los autobuses (+290%), seguidos de las motocicletas (+120%) y los camiones de una unidad (+94%).</p>

<p>En fin de semana desaparecen los picos asociados a la entrada y salida del trabajo: el flujo se concentra de media mañana a la noche, aproximadamente entre las 10:00 y las 20:00.</p>

<p>El impuesto busca desincentivar el uso del automóvil mediante una tarifa más alta, ya que los autos representan la mayor parte de las entradas a la zona (56%). East 60th St es el cruce con más entradas, aunque en él predominan los taxis; West Side Highway y Lincoln Tunnel destacan por su alta proporción de autos, cercana al 72%.</p>

<p>Al contrastar estos resultados con el modelo, la predicción del precio no se cumple en la mayoría de los casos: solo 5 de 20 cambios en las fronteras de tarifa van en la dirección esperada. Una explicación es que los automovilistas planean su viaje según la hora a la que necesitan llegar a su destino, por lo que el horario de trabajo pesa más que la diferencia de tarifa y las entradas aumentan aunque el peaje suba. Los taxis apoyan esta lectura: su cargo es el mismo a cualquier hora y, aun así, sus entradas también aumentan en la mañana (+53%), lo que sugiere que el ritmo del día explica buena parte del patrón. Con estos datos no es posible medir la congestión ni separar el efecto del peaje de la demanda habitual de cada hora.</p>
</section>
<section id="fuentes"><h2>Fuentes y material reproducible</h2><ul class="fuentes"><li><a href="https://data.ny.gov/d/t6yz-b64h">MTA: entradas de vehículos a la zona de cobro</a>. Las observaciones utilizadas son las incluidas en el repositorio.</li><li><a href="https://www.mta.info/fares-tolls/tolls/congestion-relief-zone/about">MTA: horarios, tarifas y créditos</a>.</li><li><a href="https://github.com/isaacacostaes/proyecto-m5">Repositorio del proyecto en GitHub</a>: datos originales, scripts y resultados.</li><li><a href="https://github.com/isaacacostaes/proyecto-m5/blob/main/analisis/resultados/entradas_autos_tres_horas.md">Tabla completa y definición de los porcentajes</a>.</li></ul></section>
</main>
<footer><p>Proyecto académico · Cargo por congestión de Nueva York · Diciembre de 2026.</p><p>Autor: pendiente de confirmar. Resultados descriptivos de entradas observadas.</p></footer>
</body>
</html>
'''
    reemplazos = {"DIAS": str(sum(dias)), "SEMANA": str(dias[0]), "FIN": str(dias[1]),
                  "BLOQUES": str(len(semana)), "GRUPOS": str(len(grupos)),
                  "PICO_SEMANA": pico_semana["horario"], "PICO_FIN": pico_fin["horario"],
                  "ANTES_SEMANA": numero(semana[1]["promedio_entradas_bloque"]),
                  "MANANA_SEMANA": numero(semana[2]["promedio_entradas_bloque"]),
                  "CAMBIO_SEMANA": porcentaje(semana[2]["cambio_porcentual"]),
                  "CAMBIO_FIN": porcentaje(fin[2]["cambio_porcentual"]),
                  "MAX_FIN": numero(pico_fin["promedio_entradas_bloque"]),
                  "RAZON": f'{float(semana[2]["promedio_entradas_bloque"]) / float(semana[1]["promedio_entradas_bloque"]):.2f}',
                  "FILAS": "\n".join(renglones)}
    for clave, valor in reemplazos.items():
        pagina = pagina.replace(f"@{clave}@", valor)
    assert "@FILAS@" not in pagina
    pagina = integrar_perfiles(pagina, RAIZ)
    pagina = insertar_grafica(pagina, RAIZ)
    pagina = integrar_comparacion_vehiculos(pagina, RAIZ)
    pagina = integrar_orden(pagina, RAIZ)
    pagina = finalizar_pagina(pagina, RAIZ)
    pagina = enriquecer_pagina(pagina, RAIZ)
    pagina = integrar_temporalidad(pagina, RAIZ)
    (sitio / "index.html").write_text(pagina, encoding="utf-8")
    print("Generados: sitio/index.html, figura SVG y CSV descargable.")


if __name__ == "__main__":
    main()
