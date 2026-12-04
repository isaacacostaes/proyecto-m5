# Avance del proyecto: cargo por congestión de Nueva York

Fecha del registro: 30 de noviembre de 2026.

Este archivo documenta el estado técnico del trabajo realizado con Codex. No sustituye la bitácora individual evaluada ni la revisión de un compañero.

## Ubicación y estado

- Carpeta: `C:\Users\lucvo\Desktop\Congestion\2_congestion (1)\2_congestion`.
- Se leyeron `README.md`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `RUBRICA.md`, `datos/README.md`, `bitacora.md` y la plantilla de especificación.
- La plantilla se llenó como borrador a solicitud expresa del estudiante. El nombre y la revisión cruzada siguen pendientes.
- Los archivos nuevos y la plantilla modificada están guardados localmente; al registrar este avance todavía no tienen un nuevo commit ni se han subido a GitHub.
- El último estado remoto comprobado durante la conversación no mostraba un repositorio conectado; falta confirmar la URL de destino antes de subir el trabajo.

## Pregunta y enfoque

Se estudia cómo cambian las entradas horarias a la zona de cobro al comenzar y terminar Peak, por clase de vehículo, cruce y tipo de día.

El modelo es el de externalidades e impuesto pigouviano: los usuarios consideran su costo privado, mientras que un viaje puede imponer demoras a terceros. El impuesto ideal iguala el daño marginal externo en el óptimo; no se presupone que la tarifa observada sea óptima.

El análisis compara ventanas del mismo día y reporta asociaciones descriptivas. No identifica el efecto causal del peaje ni estima elasticidades.

## Datos y validaciones

- Fuente de las observaciones: los tres CSV existentes en `datos/`; no se incorporaron datos nuevos.
- Cobertura: del 5 de enero de 2025 al 21 de noviembre de 2026.
- Registros: 1,185,264; 686 días, 12 cruces y seis clases de vehículo.
- Se comprobaron claves únicas, ausencia de faltantes, conteos enteros no negativos, correspondencia con catálogos y horarios tarifarios.
- Muestra principal: 684 días completos. Se separaron el 9 de marzo de 2025 y el 8 de marzo de 2026, ambos con 23 horas; su inclusión se evaluó como sensibilidad.
- Se verificó mediante SHA-256 que los CSV originales no cambiaron durante la ejecución.
- Se contrastó una cifra principal de autos entre semana directamente contra el CSV original.

## Método implementado

1. Sumar entradas por fecha, hora y grupo de interés.
2. Emparejar las ventanas anteriores y posteriores al cambio de tarifa dentro del mismo día.
3. Calcular promedios con igual peso por fecha.
4. Reportar niveles, diferencias absolutas, variaciones porcentuales y número de días pareados.
5. Repetir por vehículo, cruce y combinación de ambos.
6. Evaluar ventanas de dos horas, separación por año y días de 23 horas con ventanas observadas.

La variación principal se define como `100 × (promedio posterior / promedio anterior − 1)`. No es el promedio de los porcentajes diarios. Si el denominador es cero, la variación queda indefinida.

Peak se define como 05:00–21:00 de lunes a viernes y 09:00–21:00 sábados y domingos. Lunes a viernes incluye festivos. Las entradas por vías excluidas se analizan por separado.

## Resultados principales de autos, pickups y vans

Comparaciones de ventanas de una hora, usando días completos:

| Tipo de día | Cambio | Variación de entradas por hora | Días pareados |
|---|---|---:|---:|
| Lunes a viernes | Inicio Peak, 05:00 | +58.43% | 490 |
| Lunes a viernes | Fin Peak, 21:00 | +5.53% | 490 |
| Fin de semana | Inicio Peak, 09:00 | +2.95% | 194 |
| Fin de semana | Fin Peak, 21:00 | +1.31% | 194 |

La predicción descriptiva simple de caída al iniciar Peak y aumento al terminarlo coincide en dos de las cuatro comparaciones de autos. Esto no refuta por sí solo la teoría manteniendo lo demás constante: la demanda también cambia con la hora.

Al ampliar a ventanas de dos horas, la variación al terminar Peak pasa a −10.85% entre semana y −10.00% en fin de semana. El resultado nocturno es sensible a la ventana elegida y no debe presentarse como un efecto causal identificado.

Los taxis/FHV se describen aparte porque el cargo por viaje de los inscritos en ese régimen no cambia entre Peak y Overnight. No constituyen un grupo de control causal.

## Aclaración sobre la proporción del peaje

Para autos con E-ZPass, la tarifa publicada es 9 USD en Peak y 2.25 USD en Overnight:

- La tarifa baja equivale al 25% de la alta: `2.25 / 9 = 0.25`.
- Pasar de alta a baja representa una reducción del 75%.
- Pasar de baja a alta representa un aumento del 300%: `(9 − 2.25) / 2.25 × 100`.
- Estas proporciones comparan dos tarifas; no son una tasa sobre el ingreso o el costo del viaje y no estiman el impuesto pigouviano óptimo.

## Archivos producidos

- [Especificación completada](especificacion/plantilla_spec.md).
- [Script reproducible](analisis/analizar_congestion.py).
- [Informe de investigación y análisis](analisis/resultados/informe_investigacion_y_analisis.txt).
- [Auditoría, versiones y huellas de datos](analisis/resultados/auditoria.json).
- Trece tablas CSV en `analisis/resultados/`, con perfiles horarios, comparaciones y sensibilidades.
- [Perfil horario por vehículo](sitio/figuras/perfil_horario_por_vehiculo.png).
- [Cambios por vehículo](sitio/figuras/cambios_por_vehiculo.png).
- [Cambios de autos por cruce](sitio/figuras/cambios_autos_por_cruce.png).

## Reproducción

Desde la raíz del proyecto, con las dependencias de `requirements.txt` instaladas:

```powershell
python analisis/analizar_congestion.py
```

El script valida los datos, forma grupos, empareja horas, calcula métricas y genera tablas, figuras e informe. No modifica los CSV originales, la página ni la bitácora. No utiliza procedimientos aleatorios.

## Fuentes documentales consultadas

Se consultaron documentos oficiales para contextualizar el análisis; las observaciones analizadas siguen siendo exclusivamente las del repositorio.

- [Catálogo de datos MTA, conjunto t6yz-b64h](https://data.ny.gov/d/t6yz-b64h).
- [MTA: horarios, tarifas y créditos](https://www.mta.info/fares-tolls/tolls/congestion-relief-zone/about).
- [MTA: régimen de taxis y FHV](https://www.mta.info/fares-tolls/tolls/congestion-relief-zone/taxi-fhv-tolls).
- [FHWA: costos marginales y eficiencia](https://www.fhwa.dot.gov/policy/hcas/final/three.cfm).

## Limitaciones y pendientes

Los datos no contienen un periodo anterior al programa, contrafactual, precios individuales efectivamente pagados, velocidades ni costos externos. No permiten calcular causalidad, recaudación, bienestar o el peaje óptimo. Las rutinas laborales, el ocio, el clima y la estacionalidad pueden explicar parte de los patrones. Las entradas no equivalen a vehículos únicos; el archivo horario tampoco distingue explícitamente las dos ocurrencias de la hora repetida de otoño.

Pendientes:

1. Confirmar el nombre y revisar el borrador de especificación y las decisiones metodológicas.
2. Realizar y registrar una revisión auténtica de un compañero.
3. Redactar la bitácora individual y las conclusiones de la página, conforme a `AGENTS.md`.
4. Incorporar los resultados revisados a `sitio/index.html`, que permanece como plantilla.
5. Confirmar la URL del repositorio de GitHub, registrar los cambios en un commit y subirlos.
6. Publicar el sitio mediante Vercel y preparar la defensa oral.

Para la defensa: explicar por qué no se comparan totales brutos de franjas con distinta duración y por qué un aumento al iniciar Peak no basta para atribuir el patrón al precio.

## Actualización del 2 de diciembre de 2026: tabla y sitio explicativo

Este apartado actualiza el registro del 30 de noviembre. Es una nota de avance técnico; no sustituye la bitácora individual ni las conclusiones del estudiante.

### Tabla por bloques de tres horas

Se calcularon entradas promedio de autos, pickups y vans, sumando los cruces y separando lunes a viernes (490 días, incluidos festivos) de fines de semana (194 días). Se conservaron los 684 días completos y se excluyeron las entradas por vías excluidas.

Cada porcentaje compara el bloque con el inmediatamente anterior del mismo tipo de día:

`Cambio (%) = 100 × (promedio del bloque actual / promedio del bloque anterior − 1)`.

| Horario | Lunes a viernes | Fin de semana |
|---|---:|---:|
| 00:00–03:00 | Base inicial | Base inicial |
| 03:00–06:00 | +114.85% | −20.13% |
| 06:00–09:00 | +229.38% | +207.95% |
| 09:00–12:00 | −10.90% | +37.61% |
| 12:00–15:00 | −10.22% | +15.24% |
| 15:00–18:00 | +3.01% | −1.99% |
| 18:00–21:00 | −19.72% | −15.11% |
| 21:00–24:00 | −27.65% | −23.80% |

Los porcentajes corresponden al flujo observado de entradas, no al impuesto. No identifican efectos causales ni elasticidades. Los bloques de tres horas no coinciden necesariamente con los cambios de tarifa y complementan las ventanas del análisis principal.

Archivos:

- [Script de cálculo](analisis/tabla_tres_horas.py): lee los datos originales y genera la tabla.
- [Tabla documentada](analisis/resultados/entradas_autos_tres_horas.md).
- [Resultados CSV](analisis/resultados/entradas_autos_tres_horas.csv).

### Cambios en el sitio

Se sustituyó la plantilla de [sitio/index.html](sitio/index.html) por una página explicativa con:

- Pregunta del proyecto y alcance de esta visualización.
- Explicación de externalidades e impuesto pigouviano.
- Gráfica de entradas promedio por bloques de tres horas, con series separadas para entre semana y fin de semana.
- Lectura descriptiva de los máximos y los cambios de entradas.
- Tabla de niveles y porcentajes, y descarga del CSV.
- Explicación de los datos, filtros, fórmula, limitaciones y fuentes.

La gráfica muestra niveles de entradas por bloque; la tabla contiene los cambios porcentuales. La figura se limita a autos, pickups y vans: no representa las seis clases del análisis general.

El nombre del autor y las conclusiones personales siguen pendientes. No se redactó la bitácora evaluada.

Archivos añadidos:

- [Generador del sitio](analisis/construir_sitio_congestion.py): genera el HTML, la figura y el CSV descargable.
- [Figura SVG](sitio/figuras/entradas_autos_tres_horas.svg).
- [CSV descargable desde el sitio](sitio/datos/entradas_autos_tres_horas.csv).

### Reproducción y validaciones

Desde la raíz del proyecto, con Python 3.11 o posterior:

```powershell
python analisis/tabla_tres_horas.py
python analisis/construir_sitio_congestion.py
```

Ambos scripts usan la biblioteca estándar. Los CSV originales no se modifican.

Se recalculó la tabla desde los datos originales y se comprobó que reproduce los porcentajes presentados. Se verificaron la estructura XML de la figura, la igualdad del CSV descargable con el resultado original y la coherencia de los porcentajes.

La página se probó en Edge sin ventana visible, con tamaños de escritorio (1440 × 1000) y móvil (390 × 844). Se comprobó la carga de la gráfica, las ocho filas de la tabla, los enlaces internos y la ausencia de errores de página y desbordamiento horizontal del documento. La gráfica y la tabla permiten desplazamiento dentro de sus contenedores en pantallas pequeñas.

### GitHub y publicación

Repositorio confirmado: [isaacacostaes/proyecto-m5](https://github.com/isaacacostaes/proyecto-m5), rama `main`.

Commits creados y subidos correctamente:

- `bcd665e`: tabla reproducible de entradas de autos por bloques de tres horas.
- `717be8f`: gráfica y explicación del proyecto en el sitio.

[HTML publicado en el repositorio](https://github.com/isaacacostaes/proyecto-m5/blob/main/sitio/index.html).

El envío a GitHub está confirmado. No se confirmó un despliegue de Vercel ni su URL. Si el proyecto está conectado a la rama `main`, estos cambios pueden activar su despliegue automático.

### Pendientes actualizados

1. Confirmar el nombre del estudiante y revisar la especificación.
2. Realizar la revisión auténtica de un compañero.
3. Redactar la bitácora y las conclusiones personales.
4. Revisar si se incorporarán al sitio las otras clases de vehículos y las comparaciones alrededor de los cambios de tarifa del análisis principal.
5. Confirmar la conexión, el despliegue y la URL pública de Vercel.
6. Preparar la defensa oral: distinguir entradas observadas, cambios del impuesto y efectos causales.

Los demás archivos del avance inicial que estaban sin seguimiento y la especificación modificada quedaron fuera de los dos commits anteriores. Esta actualización se guarda localmente; su publicación en GitHub no forma parte de esos commits.

## Actualización del 3 de diciembre de 2026: perfiles y lectura económica

A petición del estudiante se priorizó el análisis por perfiles, conservando la pregunta, muestra, ponderación por fecha y ventanas de una y dos horas de la especificación existente. No se añadieron estimaciones causales ni procedimientos aleatorios.

- `analisis/analizar_congestion.py` también genera `perfil_horario_cruce_vehiculo.csv`: 3,456 combinaciones de tipo de día, hora, cruce y clase, con promedio de entradas y número de fechas.
- `analisis/perfiles_economicos.py` integra seis figuras horarias por vehículo y doce figuras de autos por cruce, con marcas del inicio y fin de Peak, tablas de niveles y diferencias, sensibilidad a dos horas y separación por año.
- La página presenta la comparación de tres horas como complemento y ofrece CSV descargables de los resultados principales.
- La discusión económica conecta las diapositivas de externalidades e imposición óptima con los datos: distingue el daño marginal externo del flujo de entradas, el peaje publicado del pago efectivo y las asociaciones de una respuesta causal al precio.
- `analisis/resultados/informe_perfiles_economicos.txt` documenta resultados y alcance como informe técnico, sin reemplazar las conclusiones personales.

Reproducción completa: `python analisis/reproducir_perfiles.py`.

Se recalcularon los resultados con los CSV locales y se comprobaron las huellas originales. La suma de perfiles de los cruces recupera el perfil de cada vehículo, y la suma de diferencias absolutas por cruce recupera la diferencia agregada de autos. Los porcentajes por cruce no se promedian sin ponderar.

Además, se recalcularon de forma independiente las 3,456 medias conjuntas con la biblioteca estándar. La página se probó en Edge sin ventana visible a 1440 × 1000 y 390 × 844, abriendo todos los desplegables: cargaron las 19 figuras, funcionaron los enlaces internos y las rutas de descarga, y no hubo desbordamiento horizontal del documento ni errores de página. Gráficas y tablas pueden desplazarse dentro de sus contenedores. Los CSV descargables son idénticos a los resultados del análisis.

Siguen pendientes el nombre del autor, la revisión cruzada auténtica, las conclusiones y la bitácora del estudiante. Esta ampliación es local: no se ha creado un commit, enviado cambios a GitHub ni confirmado un nuevo despliegue de Vercel.

## Actualización del 4 de diciembre de 2026: una gráfica explicativa principal

Se creó una figura de autos, pickups y vans con dos paneles, entre semana y fin de semana. Ambos conservan las 24 horas y las mismas escalas, con eje vertical desde cero. La franja Peak aparece sombreada; cuatro anotaciones destacan los cambios inmediatos al comenzar y terminar Peak. La sensibilidad nocturna a dos horas aparece junto a la figura. Los demás perfiles se conservan en un desplegable para exploración.

La figura reutiliza los perfiles y comparaciones ya definidos en la especificación; no cambia la muestra, la ponderación ni las ventanas. `analisis/grafica_explicativa.py` comprueba que niveles y porcentajes coincidan con los CSV del análisis y genera SVG, PNG y versiones legibles en móvil. Se ejecuta desde el generador habitual del sitio y desde `python analisis/reproducir_perfiles.py`.

Se consultaron la ficha editorial y la presentación pública del autor de *Better Data Visualizations* (Schwabish, 2021), además del artículo de Sarah Leo *Mistakes, we’ve drawn a few* (2019), publicado por The Economist en Medium. Se aplicaron anotaciones integradas, colores con función explícita, escalas comunes y jerarquía del contenido. No se afirma haber consultado el texto integral del libro. Las referencias y decisiones aparecen en `analisis/resultados/nota_diseno_grafica_explicativa.txt` y en un desplegable del sitio.

La gráfica distingue el perfil observado de una respuesta causal al peaje. La prueba local revisó ocho comparaciones reproducibles, las descargas, todas las imágenes, los enlaces internos y el diseño en escritorio, tableta y móviles de 390 y 320 píxeles. Las conclusiones personales y la bitácora siguen reservadas al estudiante.

## Actualización del 4 de diciembre de 2026: comparación visible de las seis clases

A petición del estudiante se añadieron dos gráficas conjuntas, una por tipo de día. Cada una compara las seis clases mediante puntos y etiquetas directas, con columnas para inicio y fin de Peak. Las escalas son distintas entre columnas para conservar legibilidad, pero cada columna mantiene la misma escala entre ambos tipos de día. Los taxis/FHV se distinguen con puntos huecos y una aclaración de su régimen inscrito por viaje.

Los seis perfiles horarios individuales permanecen en un desplegable, al igual que las tablas completas. La figura de autos conserva el día completo como contexto. La comparación conjunta utiliza las 24 variaciones de una hora ya definidas; el CSV descargable añade niveles, diferencias absolutas y las 24 variaciones de dos horas. No se normalizaron perfiles ni se estimaron elasticidades.

`analisis/comparar_vehiculos.py` comprueba los 48 cambios contra los perfiles horarios y se integra al generador habitual. Se añadió un puente explicativo entre costo privado, demoras impuestas a terceros y costo marginal social, y el impuesto ideal t* = D′(Q*). Se aclara que las entradas no miden el daño externo por clase ni identifican el peaje óptimo.

Las nuevas figuras se verificaron en escritorio, tableta y celulares de 390 y 320 píxeles, junto con los desplegables, las descargas y los enlaces internos. Los datos originales y las conclusiones personales no se modificaron.


## Entrega del 4 de diciembre de 2026: orden del sitio y presentación

A solicitud del estudiante se ordenó la página como una historia: vista general de autos por tres horas; perfiles de las seis clases; cambios horarios de autos; comparación porcentual entre clases; sensibilidad y cruces; explicación económica y síntesis final. La tabla de tres horas se conserva en un desplegable.

La figura de perfiles reúne los 288 promedios horarios existentes. La síntesis final reúne las 24 variaciones de una hora en una matriz, con colores por signo y valores exactos. Las escalas propias de los perfiles y los límites de causalidad permanecen explícitos. No se añadieron datos ni métricas de inferencia.

Se creó una presentación de 16 diapositivas en PowerPoint editable, PDF y HTML autónomo, disponible en `presentacion/` y desde las descargas del sitio. Explica la fuente MTA, muestra y unidad de observación, horarios y regímenes de cobro, externalidades e impuesto pigouviano, método, historia de resultados, sensibilidad y conclusiones limitadas a la evidencia. Las conclusiones de la presentación se elaboraron por petición expresa del estudiante; la bitácora y la sección personal del autor no se modificaron.

Para reproducir las figuras y la página: `python analisis/reproducir_perfiles.py`. Después, `python presentacion/generar_presentacion.py` actualiza la presentación. El PowerPoint se genera con biblioteca estándar; PDF y captura SVG usan Playwright/Edge disponibles localmente. No se instalaron programas.

La entrega se comprueba con las relaciones y XML del PPTX, la cantidad de páginas del PDF, la carga de figuras y enlaces, el orden de las secciones y la ausencia de texto recortado en las diapositivas. Se conserva respaldo de los archivos sustituidos.


## Integración del paquete de revisión del 4 de diciembre de 2026

Se integró el paquete `cambios_para_codex`: gráfica `resumen_objetivo` como figura principal; secuencia pregunta, resumen, modelo, datos, resultados, evaluación, límites, conclusiones personales, presentación y fuentes; cuatro diapositivas como presentación vigente. El cálculo se integra después del análisis y antes del sitio y reproduce 5 coincidencias de 20 signos entre cinco clases del régimen general, excluyendo taxis/FHV. El conteo no se interpreta como prueba estadística de impacto.

La tabla de tres horas pasa a complemento desplegable, la matriz anterior queda fuera del flujo, y los cruces se reúnen en un desplegable. Se corrige el cero negativo en la tabla de cruces. Las explicaciones largas de límites se concentran en una sola sección.

El usuario confirmó a Isaac Lucio Acosta Estrada como único integrante, corrigiendo la referencia del paquete a dos compañeros. Se actualizó el sitio, la especificación y la autoría de la presentación corta. No se redactaron la bitácora ni las conclusiones personales de la página. La versión larga se conserva sin enlaces y con la corrección de «Sin identificación».


## Segunda revisión del 4 de diciembre de 2026: composición, mapa y cinco diapositivas

Se integró el paquete anidado `cambios_para_codex/cambios_para_codex`. `composicion_datos.py` calcula entradas diarias y participaciones por seis clases y doce cruces, con ponderación por el número de fechas. `mapa_cruces.py` comprueba la mezcla por clase y dibuja un esquema de ubicaciones aproximadas y dos mapas de calor con escala común de entradas por hora. Los datos geográficos no se descargaron y se aclara que volumen no equivale a congestión.

La composición aparece en datos y se ofrece como CSV. El mapa se muestra antes del detalle desplegable de cruces. La gráfica del objetivo elige de los datos la segunda clase por entradas diarias, taxis/FHV, que aparece en gris como contexto. El conteo permanece en 5 de 20.

La presentación vigente se sustituyó por la versión proporcionada de cinco diapositivas, manteniendo a Isaac Lucio Acosta Estrada como único integrante. No se modificaron datos originales, bitácora ni conclusiones personales. Se verifican ponderación, conservación de totales, filas, autoría, reproducción y funcionamiento del despliegue.


## Cierre de avance: sitio, conclusiones y código QR

Registro local: 04/12/2026 13:40. Integrante único confirmado: **Isaac Lucio Acosta Estrada**.

Esta nota registra el avance técnico y las decisiones del autor. No sustituye la bitácora individual evaluada.

### Estado publicado

- Sitio: [proyecto-m5-six.vercel.app](https://proyecto-m5-six.vercel.app/).
- Repositorio: [isaacacostaes/proyecto-m5](https://github.com/isaacacostaes/proyecto-m5), rama `main`.
- Último cambio de contenido antes de este registro: `02343df`. El código y el HTML se enviaron a GitHub y se confirmó su publicación en Vercel.
- Se verificó la visualización en computadora y celular, la carga de las figuras y las rutas de descarga.

### Organización vigente del sitio

1. Pregunta del proyecto y cifras de la muestra.
2. Gráfica principal `resumen_objetivo`: perfil de autos, referencia de taxis/FHV en gris y cambios al iniciar y terminar Peak.
3. Modelo de externalidades, impuesto pigouviano y predicción del precio.
4. Datos MTA, método y composición de las seis clases y los doce cruces.
5. Resultados: perfiles horarios, cambios de autos, comparaciones por vehículo, sensibilidad y mapa de cruces.
6. Evaluación económica y límites, concentrados en su sección.
7. Conclusiones del autor, presentación corta, QR para compartir y fuentes.

La tabla y la gráfica de tres horas permanecen como complemento desplegable; las doce gráficas por cruce y su tabla se conservan en un solo desplegable. La matriz de síntesis anterior sigue guardada como archivo, fuera del flujo principal.

### Análisis y cifras comprobadas

- Datos originales: 1,185,264 registros, 686 fechas; muestra principal de 684 días completos (490 de lunes a viernes y 194 de fin de semana).
- Se conservaron las huellas de los CSV de `datos/`; no se modificaron ni se descargaron observaciones nuevas.
- La composición se contrastó directamente con los datos originales: **485,053.55 entradas promedio por día**, aproximadamente 485,054, con el mismo total al agrupar por clases o por cruces.
- Autos, pickups y vans: 56.00% de las entradas; taxis/FHV: 38.17% y segunda clase por volumen diario.
- La gráfica del objetivo conserva **5 coincidencias de signo entre 20 comparaciones** de una hora para cinco clases del régimen general, excluyendo taxis/FHV del conteo. Es una descripción de signos, no una prueba de eficacia causal.
- El mapa presenta volumen, mezcla de vehículos y hora de mayor flujo; su contorno y ubicaciones son aproximados. No mide congestión.
- Se mantiene la sensibilidad de autos al terminar Peak: +5.53% con una hora frente a −10.85% con dos horas entre semana; +1.31% frente a −10.00% en fin de semana.

### Presentación vigente

La versión vigente es la de **cinco diapositivas**, recibida en el paquete anidado `cambios_para_codex/cambios_para_codex` y actualizada con el nombre del único integrante:

- [PowerPoint local](presentacion/corta/presentacion_congestion_corta.pptx).
- [PDF local](presentacion/corta/presentacion_congestion_corta.pdf).
- [PowerPoint publicado](https://proyecto-m5-six.vercel.app/descargas/presentacion_congestion_corta.pptx).
- [PDF publicado](https://proyecto-m5-six.vercel.app/descargas/presentacion_congestion_corta.pdf).

Las versiones anteriores permanecen como material previo y no están enlazadas desde la sección vigente del sitio.

### Conclusiones proporcionadas por el autor

El autor entregó cinco párrafos y pidió incorporarlos en `#conclusiones`. Se conservaron tal como los proporcionó. El texto quedó en `analisis/construir_sitio_congestion.py`, de modo que se mantiene al regenerar la página. Se publicó en el commit `8411944` y se confirmó en Vercel.

La edición consistió en insertar el texto del autor; no supuso una nueva estimación empírica ni una reescritura de sus conclusiones.

### Código QR

- Se añadió la sección [Compartir](https://proyecto-m5-six.vercel.app/#compartir), con QR visible y enlaces de descarga.
- Archivos: `sitio/figuras/qr_sitio.png` y `sitio/figuras/qr_sitio.svg`.
- Destino codificado: `https://proyecto-m5-six.vercel.app/`.
- Se decodificó el PNG y la imagen renderizada en escritorio y móvil para comprobar el destino.
- La integración está en `analisis/integrar_composicion_mapa.py`; se conserva al generar el sitio. Los archivos QR son recursos estáticos del repositorio y no añaden dependencias al análisis.
- Commit publicado: `02343df`.

### Archivos y reproducción

- `analisis/reproducir_perfiles.py`: ejecuta el análisis, la composición, el mapa, el resumen y la construcción del sitio.
- `analisis/composicion_datos.py`: tabla de entradas diarias y participaciones por clases y cruces.
- `analisis/mapa_cruces.py`: mapa esquemático y perfiles horarios de los cruces.
- `analisis/grafica_objetivo.py`: resumen del objetivo y conteo de coincidencias de signo.
- `analisis/integrar_paquete.py`: orden de la página, método, límites, autoría y enlaces de la presentación.
- `analisis/integrar_composicion_mapa.py`: tablas de composición, mapa y sección del QR.
- `analisis/construir_sitio_congestion.py`: plantilla principal y texto de las conclusiones entregadas por el autor.

Desde la raíz del repositorio:

```powershell
python analisis/reproducir_perfiles.py
```

No editar únicamente `sitio/index.html`: es un archivo generado. Las correcciones persistentes deben hacerse en los scripts correspondientes.

### Historial reciente

- `b56d24a`: composición diaria y mapa de cruces en el flujo reproducible.
- `d822785`: composición y mapa visibles, con actualización de la paleta.
- `6294247`: presentación corta de cinco diapositivas.
- `8411944`: conclusiones suministradas por el autor.
- `02343df`: QR para abrir y compartir la página desde el celular.

### Pendientes personales

- Completar la bitácora individual y registrar la revisión cruzada auténtica de la especificación, si todavía no se han realizado.
- Revisar personalmente las conclusiones y preparar la defensa: distinguir entradas, congestión, coincidencia de signos y efecto causal.

Los paquetes de cambios y sus instrucciones se conservaron como archivos locales recibidos; no se incluyeron automáticamente en los commits del producto.

## Ampliación del 4 de diciembre de 2026: evolución mensual

Por solicitud del estudiante se añadió `analisis/temporalidad_mensual.py` y su llamada en `analisis/reproducir_perfiles.py`. La especificación documenta el promedio diario por mes para el total y las seis clases, manteniendo la muestra principal de días completos.

Se generan dos figuras PNG/SVG (total y seis paneles), una tabla mensual, la serie diaria intermedia, comparaciones de extremos y una nota metodológica en `analisis/resultados/temporalidad_mensual.md`. Los meses con cobertura parcial quedan señalados. También se comparan el primer y último mes calendario completos, con advertencia de estacionalidad y mezcla de tipos de día.

Esta ampliación corresponde a archivos locales y documentación técnica. La publicación previamente registrada no implica que estos nuevos archivos estén en GitHub o Vercel. No se modifican datos originales, bitácora, conclusiones del autor, página ni presentación.


## Integración del paquete temporal actualizado: 4 de diciembre de 2026

Se integraron los scripts de comparación interanual y variación mensual del paquete exterior `cambios_para_codex`. Las figuras aparecen en la sección `#temporalidad`, antes de la evaluación económica, con tablas descargables y método. La serie continua anterior se conserva en un desplegable. El comando completo ejecuta ambos scripts antes de construir la página.

La ventana comparable es 5 de enero–21 de noviembre en cada año, con 320 días completos por año: total −3.99%, autos −7.37%, taxis/FHV +1.47%. La variación mensual reproduce las 161 medias calculadas previamente. Son comparaciones distintas del +3.85% entre enero de 2025 y noviembre de 2026.

Se sustituyó la presentación vigente y sus descargas por la versión recibida de seis diapositivas. El sitio conserva a Isaac Lucio Acosta Estrada como único autor, las conclusiones proporcionadas por él y el QR. Se mantienen las correcciones de los generadores anteriores. Los datos originales y la bitácora no se modifican. La validación y el estado de publicación se registran al finalizar la integración.

Validación de integración: el comando completo terminó correctamente; Edge a 1440 y 390 px cargó todas las imágenes, enlaces internos y rutas locales sin errores ni desbordamiento, incluidos los desplegables abiertos. Se verificaron las seis páginas del PDF, seis diapositivas del PPTX, copias de descarga idénticas, SVG válidos y huellas originales de datos sin cambios. Las conclusiones del sitio y la bitácora coinciden con la versión previa.

Publicación confirmada: integración enviada a `main` en el commit `06617d4`. La URL https://proyecto-m5-six.vercel.app/#temporalidad sirve la sección nueva; se comprobó que el HTML, las dos figuras SVG, los dos CSV y las descargas PDF/PPTX coinciden con la versión local (normalizando saltos de línea de Git en archivos de texto). Todas las rutas verificadas respondieron HTTP 200.
