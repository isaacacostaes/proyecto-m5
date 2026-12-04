# Cargo por congestión de Nueva York

Proyecto integrador de los Módulos 1 y 5. Concentración de Economía Aplicada y Ciencia de Datos para el Bien Público. Diciembre de 2026.

## La pregunta

¿Cómo cambian las entradas a la zona de cobro entre las horas de tarifa alta y las de tarifa baja, por tipo de vehículo y por cruce?

## El modelo

Externalidades e impuesto pigouviano, del Módulo 1.

## Los datos

MTA, entradas a la zona de cobro por hora, cruce y tipo de vehículo, del 5 de enero de 2025 al 21 de noviembre de 2026. Están en `datos/`, ya limpios; el archivo `datos/README.md` describe cada variable, la fuente y las limitaciones.

## Qué tienes que hacer

1. **Spec** (`especificacion/plantilla_spec.md`), antes de pedirle código al agente.
2. **Análisis.** Construye el perfil de entradas por hora del día y mide qué pasa alrededor de las horas en que cambia la tarifa (de Overnight a Peak y de regreso). Compara tipos de vehículo y días hábiles contra fin de semana.
3. **Página.** Publica tus resultados en `sitio/index.html`. Debe contener: El perfil horario con el cambio de tarifa marcado y qué dice eso sobre quién responde al precio.
4. **Bitácora** (`bitacora.md`): qué le pediste al agente, qué salió mal y cómo lo corregiste.
5. **Defensa.** Diez minutos sobre tu página publicada y cinco de preguntas.

## Cómo se califica (10 puntos)

- Spec, incluida la revisión de la spec de un compañero: 2.
- Análisis reproducible y bitácora: 2.
- Página publicada (claridad, figuras legibles, fuentes citadas, liga que funciona): 3.
- Defensa: 3.

Los niveles de cada criterio están en `RUBRICA.md`.

## Calendario

- Lunes 30 de noviembre: asignación del proyecto y taller de GitHub. Spec (una página) antes de las 23:59.
- Martes 1 de diciembre: revisión cruzada de specs y taller de HTML y Vercel. El sitio queda en línea desde ese día, aunque esté vacío.
- Miércoles 2 de diciembre: taller de visualización. Llega con la primera versión de una figura.
- Jueves 3 de diciembre: sesión de trabajo y ensayo. Sitio, repo y bitácora antes de las 23:59.
- Viernes 4 de diciembre: defensa individual sobre la página publicada.

## Instalación (una sola vez)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## El agente

Puedes usar Claude Code (`claude`), Codex (`codex`) o Antigravity (`agy`). Ábrelo dentro de esta carpeta. Las reglas del curso están en `CLAUDE.md`, `AGENTS.md` y `GEMINI.md`, que son idénticos: cada agente lee el suyo. No los modifiques. Anota en la bitácora qué agente usaste.

## Publicación

Para reproducir el análisis completo y la página de perfiles con los datos locales:

```powershell
python analisis/reproducir_perfiles.py
```

Este comando valida los datos y genera los perfiles horarios de las seis clases de vehículos y sus combinaciones con los doce cruces, las comparaciones de una y dos horas, las tablas y el sitio estático. No descarga datos. La página mantiene separadas las asociaciones descriptivas y la discusión teórica del impuesto pigouviano; las conclusiones personales y la bitácora corresponden al estudiante.

El código vive en tu repositorio de GitHub. En Vercel, importa el repositorio y pon `sitio` como directorio raíz. Cada cambio que subas a GitHub actualiza la página.


## Presentación

La carpeta `presentacion/` contiene el PowerPoint editable, el PDF y una versión HTML autónoma. El sitio ofrece las mismas descargas. Después de reproducir el análisis, actualiza la presentación con `python presentacion/generar_presentacion.py`. El generador no descarga datos ni instala programas; usa biblioteca estándar para PPTX y Playwright/Edge del entorno para PDF y captura de SVG.


## Presentación vigente y autor

Integrante único: Isaac Lucio Acosta Estrada. La presentación vigente tiene seis diapositivas y está en `presentacion/corta/`, con copias en las descargas del sitio. La versión larga se conserva como material anterior, sin enlaces en la página principal. `python analisis/reproducir_perfiles.py` genera la gráfica `resumen_objetivo` y la página con el nuevo orden; imprime 5 de 20 coincidencias de signo, excluyendo taxis/FHV.


## Composición y mapa de cruces

La revisión anidada añade `analisis/composicion_datos.py` y `analisis/mapa_cruces.py` al comando reproducible. La tabla de composición conserva ponderación por días y suma de horas; el esquema muestra volumen y mezcla, con ubicaciones aproximadas, no congestión. La presentación vigente tiene seis diapositivas. El integrante único sigue siendo Isaac Lucio Acosta Estrada.

## Temporalidad mensual

Para ver cómo evolucionan las entradas desde el inicio hasta el final disponible, ejecutar `python analisis/temporalidad_mensual.py` (también integrado al comando completo). Genera dos figuras, `sitio/figuras/temporalidad_mensual_total.png` y `temporalidad_mensual_vehiculos.png`, con versiones SVG; tablas y nota metodológica en `analisis/resultados/temporalidad_mensual.md`, `temporalidad_mensual.csv` y `comparacion_temporalidad.csv`.

La métrica es el promedio diario por mes para el total y las seis clases, usando la misma muestra de días completos del análisis principal. Enero de 2025 y noviembre de 2026 se marcan como parciales. Se comparan los extremos disponibles y, por separado, el primer y último mes calendario completos. Se describen entradas, no congestión ni un efecto causal. La serie mensual continua se ofrece como complemento desplegable de la sección «Cambio en el tiempo».


## Comparación temporal integrada

El paquete actualizado añade `analisis/tendencia_temporal.py` y `analisis/estacionalidad.py` al comando completo. El primero compara las mismas fechas (5 de enero–21 de noviembre) de 2025 y 2026, con 320 días completos en cada año; el segundo compara cada media mensual con la media diaria de su clase en los 684 días completos, ponderando por fechas. El sitio presenta ambas figuras en `#temporalidad`, antes de la evaluación económica, con CSV descargables y la serie mensual continua como complemento.

Resultados verificados: total −3.99%, autos −7.37%, taxis/FHV +1.47% entre las dos ventanas anuales. No contradicen el +3.85% entre enero de 2025 y noviembre de 2026: se comparan periodos diferentes. La presentación vigente consta de seis diapositivas. El autor único sigue siendo Isaac Lucio Acosta Estrada.
