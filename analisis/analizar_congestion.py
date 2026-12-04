"""Análisis descriptivo reproducible. Ejecutar desde cualquier carpeta con Python 3.11+."""
from pathlib import Path
import hashlib
import json
import platform
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / 'analisis' / 'resultados'
FIGURAS = RAIZ / 'sitio' / 'figuras'
SALIDA.mkdir(parents=True, exist_ok=True)
FIGURAS.mkdir(parents=True, exist_ok=True)
NOMBRES = {1: 'Autos, pickups y vans', 2: 'Camiones de una unidad',
           3: 'Camiones articulados', 4: 'Autobuses', 5: 'Motocicletas', 6: 'Taxis y FHV'}
DIAS = ['Lunes a viernes', 'Fin de semana']
CLAVE = ['toll_date', 'hour_of_day', 'clase_id', 'cruce_id']
FUENTES = {
 'Datos MTA (catálogo y diccionario)': 'https://data.ny.gov/d/t6yz-b64h',
 'MTA: franjas, tarifas y créditos': 'https://www.mta.info/fares-tolls/tolls/congestion-relief-zone/about',
 'MTA: régimen de taxis y FHV': 'https://www.mta.info/fares-tolls/tolls/congestion-relief-zone/taxi-fhv-tolls',
 'FHWA: costo marginal y eficiencia': 'https://www.fhwa.dot.gov/policy/hcas/final/three.cfm',
}

def guardar(tabla, nombre):
    tabla.to_csv(SALIDA / nombre, index=False, encoding='utf-8-sig', float_format='%.8f')

def porcentaje(posterior, anterior):
    return 100 * (posterior / anterior - 1) if anterior != 0 else np.nan

def cambios(base, dimensiones, ventana=1, incluir_incompletos=False, por_ano=False,
            variable='crz_entries'):
    """Suma cruces/clases antes de promediar; empareja ventanas del mismo día."""
    if not incluir_incompletos:
        base = base[base.toll_date.isin(fechas_completas)]
    extras = ['tipo_dia', 'ano'] if por_ano else ['tipo_dia']
    grupos = extras + dimensiones
    agregado = base.groupby(['toll_date', 'hour_of_day'] + grupos, observed=True)[variable].sum().reset_index()
    registros = []
    for valores, bloque in agregado.groupby(grupos, observed=True):
        if not isinstance(valores, tuple):
            valores = (valores,)
        etiquetas = dict(zip(grupos, valores))
        inicio = 5 if etiquetas['tipo_dia'] == DIAS[0] else 9
        matriz = bloque.pivot(index='toll_date', columns='hour_of_day', values=variable)
        for cambio, hora in [('Inicio Peak', inicio), ('Fin Peak', 21)]:
            anteriores = list(range(hora - ventana, hora))
            posteriores = list(range(hora, hora + ventana))
            parejas = matriz.reindex(columns=anteriores + posteriores).dropna()
            if parejas.empty:
                continue
            antes_dia = parejas[anteriores].mean(axis=1)
            despues_dia = parejas[posteriores].mean(axis=1)
            antes, despues = antes_dia.mean(), despues_dia.mean()
            registros.append({**etiquetas, 'cambio': cambio, 'hora_cambio': hora,
                'ventana_horas': ventana, 'dias_pareados': len(parejas),
                'antes_entradas_por_hora': antes, 'despues_entradas_por_hora': despues,
                'diferencia_entradas_por_hora': despues - antes,
                'variacion_pct': porcentaje(despues, antes)})
    resultado = pd.DataFrame(registros)
    if 'clase_id' in resultado:
        resultado['vehiculo'] = resultado.clase_id.map(NOMBRES)
    if 'cruce_id' in resultado:
        resultado['cruce'] = resultado.cruce_id.map(cruces.set_index('cruce_id').detection_group)
    return resultado

def mapa(tabla, fila, nombre, titulo):
    t = tabla.copy()
    t['comparacion'] = t.tipo_dia + '\n' + t.cambio
    orden = [dia + '\n' + cambio for dia in DIAS for cambio in ['Inicio Peak', 'Fin Peak']]
    matriz = t.pivot(index=fila, columns='comparacion', values='variacion_pct').reindex(columns=orden)
    limite = max(1, float(np.nanmax(np.abs(matriz.to_numpy()))))
    fig, ax = plt.subplots(figsize=(11, max(4.8, len(matriz) * .43 + 2)))
    im = ax.imshow(matriz, cmap='RdBu_r', norm=TwoSlopeNorm(vmin=-limite, vcenter=0, vmax=limite), aspect='auto')
    ax.set_xticks(range(4), orden, fontsize=9)
    ax.set_yticks(range(len(matriz)), matriz.index, fontsize=9)
    for i in range(len(matriz)):
        for j in range(4):
            valor = matriz.iloc[i, j]
            ax.text(j, i, f'{valor:+.1f}%' if pd.notna(valor) else 'Sin base', ha='center', va='center',
                    color='white' if abs(valor) > .55 * limite else 'black')
    ax.set_title(titulo, pad=14)
    fig.colorbar(im, ax=ax, label='Cambio porcentual de entradas por hora')
    fig.text(.02, .02, 'Ventanas de una hora; días completos. Variación descriptiva: no estima efecto causal del peaje.', fontsize=9)
    fig.tight_layout(rect=(0, .05, 1, 1))
    fig.savefig(FIGURAS / nombre, dpi=180)
    plt.close(fig)

def ejecutar():
    global fechas_completas, cruces
    archivos = [RAIZ / 'datos' / n for n in ['mta_entradas_por_hora.csv', 'clases_vehiculo.csv', 'cruces.csv']]
    huellas = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in archivos}
    datos = pd.read_csv(archivos[0], parse_dates=['toll_date'])
    clases = pd.read_csv(archivos[1])
    cruces = pd.read_csv(archivos[2])
    assert not datos.isna().any().any(), 'Hay valores faltantes: revisar antes de analizar.'
    assert not datos.duplicated(CLAVE).any(), 'Hay claves repetidas: no sumar sin revisar.'
    assert clases.clase_id.is_unique and cruces.cruce_id.is_unique
    assert set(datos.clase_id) == set(clases.clase_id) == set(NOMBRES)
    assert set(datos.cruce_id) == set(cruces.cruce_id)
    assert datos.hour_of_day.between(0, 23).all()
    for columna in ['crz_entries', 'excluded_roadway_entries']:
        assert (datos[columna] >= 0).all() and (datos[columna] % 1 == 0).all()
    fechas = pd.date_range(datos.toll_date.min(), datos.toll_date.max())
    assert len(fechas) == datos.toll_date.nunique(), 'Faltan fechas completas.'
    datos['tipo_dia'] = np.where(datos.toll_date.dt.dayofweek < 5, DIAS[0], DIAS[1])
    datos['ano'] = datos.toll_date.dt.year
    inicio = np.where(datos.tipo_dia.eq(DIAS[0]), 5, 9)
    periodo = np.where((datos.hour_of_day >= inicio) & (datos.hour_of_day < 21), 'Peak', 'Overnight')
    desacuerdos = int((datos.time_period != periodo).sum())
    assert desacuerdos == 0, f'{desacuerdos} filas no coinciden con el horario publicado.'
    por_hora = datos.groupby(['toll_date', 'hour_of_day']).size()
    assert por_hora.eq(len(clases) * len(cruces)).all(), 'Hora con combinaciones incompletas.'
    cobertura = datos.groupby('toll_date').agg(filas=('hour_of_day','size'), horas=('hour_of_day','nunique'))
    fechas_completas = cobertura.index[cobertura.horas.eq(24)]
    guardar(cobertura.reset_index(), 'cobertura_por_dia.csv')
    incompletos = {str(f.date()): int(v) for f, v in cobertura.loc[cobertura.horas.ne(24), 'horas'].items()}
    auditoria = {'filas': len(datos), 'fecha_inicio': str(fechas.min().date()), 'fecha_fin': str(fechas.max().date()),
        'dias': len(fechas), 'dias_completos': len(fechas_completas), 'dias_incompletos': incompletos,
        'horas_observadas': len(por_hora), 'faltantes': 0, 'claves_duplicadas': 0,
        'desacuerdos_franja': desacuerdos, 'total_entradas_zona': int(datos.crz_entries.sum()),
        'total_vias_excluidas': int(datos.excluded_roadway_entries.sum()),
        'sha256_entradas': huellas, 'python': sys.version, 'plataforma': platform.platform(),
        'pandas': pd.__version__, 'numpy': np.__version__, 'matplotlib': matplotlib.__version__,
        'azar': 'No se utilizan procedimientos aleatorios.',
        'advertencia_horario': 'El CSV horario no permite distinguir por sí solo dos ocurrencias de una hora en otoño.'}
    (SALIDA / 'auditoria.json').write_text(json.dumps(auditoria, ensure_ascii=False, indent=2), encoding='utf-8')
    principal = datos[datos.toll_date.isin(fechas_completas)]
    diario = principal.groupby(['toll_date', 'tipo_dia', 'hour_of_day', 'clase_id']).crz_entries.sum().reset_index()
    perfil = diario.groupby(['tipo_dia', 'hour_of_day', 'clase_id']).agg(
        promedio_entradas=('crz_entries', 'mean'), dias_observados=('crz_entries', 'size')).reset_index()
    perfil['vehiculo'] = perfil.clase_id.map(NOMBRES)
    guardar(perfil, 'perfil_horario_vehiculo.csv')
    # Perfil conjunto: cada fecha pesa lo mismo dentro de cada cruce y clase.
    diario_conjunto = principal.groupby(
        ['toll_date', 'tipo_dia', 'hour_of_day', 'cruce_id', 'clase_id']
    ).crz_entries.sum().reset_index()
    perfil_conjunto = diario_conjunto.groupby(
        ['tipo_dia', 'hour_of_day', 'cruce_id', 'clase_id']
    ).agg(promedio_entradas=('crz_entries', 'mean'),
          dias_observados=('crz_entries', 'size')).reset_index()
    perfil_conjunto['vehiculo'] = perfil_conjunto.clase_id.map(NOMBRES)
    assert len(perfil_conjunto) == 24 * len(cruces) * len(clases) * 2
    guardar(perfil_conjunto.merge(cruces, on='cruce_id', validate='many_to_one'),
            'perfil_horario_cruce_vehiculo.csv')
    diario_cruce = principal.groupby(['toll_date','tipo_dia','hour_of_day','cruce_id']).crz_entries.sum().reset_index()
    perfil_cruce = diario_cruce.groupby(['tipo_dia','hour_of_day','cruce_id']).agg(
        promedio_entradas=('crz_entries','mean'), dias_observados=('crz_entries','size')).reset_index()
    guardar(perfil_cruce.merge(cruces, on='cruce_id', validate='many_to_one'), 'perfil_horario_cruce.csv')
    por_vehiculo = cambios(datos, ['clase_id'])
    guardar(por_vehiculo, 'cambios_por_vehiculo.csv')
    guardar(cambios(datos, []), 'cambios_total.csv')
    guardar(cambios(datos, ['cruce_id']), 'cambios_por_cruce.csv')
    guardar(cambios(datos, ['clase_id', 'cruce_id']), 'cambios_por_cruce_y_vehiculo.csv')
    guardar(cambios(datos, ['clase_id'], ventana=2), 'sensibilidad_dos_horas.csv')
    guardar(cambios(datos, ['clase_id'], incluir_incompletos=True), 'sensibilidad_todos_los_dias.csv')
    guardar(cambios(datos, ['clase_id'], por_ano=True), 'sensibilidad_por_ano.csv')
    guardar(cambios(datos, ['clase_id'], variable='excluded_roadway_entries'), 'cambios_vias_excluidas.csv')
    # Promedios por hora observada: las franjas tienen distinta duración.
    franjas = principal.groupby(['tipo_dia','clase_id','time_period']).agg(
        entradas=('crz_entries','sum'), filas=('crz_entries','size')).reset_index()
    franjas['horas_dia_observadas'] = franjas.filas / len(cruces)
    franjas['promedio_entradas_por_hora_zona'] = franjas.entradas / franjas.horas_dia_observadas
    franjas['vehiculo'] = franjas.clase_id.map(NOMBRES)
    guardar(franjas, 'comparacion_franjas.csv')
    plt.rcParams.update({'font.family':'DejaVu Sans', 'axes.spines.top':False, 'axes.spines.right':False})
    fig, ejes = plt.subplots(3, 2, figsize=(13, 11))
    for clase, ax in zip(NOMBRES, ejes.flat):
        for dia, color in zip(DIAS, ['#156082','#d66b20']):
            t = perfil[(perfil.clase_id == clase) & (perfil.tipo_dia == dia)]
            ax.plot(t.hour_of_day, t.promedio_entradas, label=dia, color=color, linewidth=2)
        for hora, color, estilo in [(5,'#156082','--'),(9,'#d66b20','--'),(21,'#444444',':')]:
            ax.axvline(hora, color=color, linestyle=estilo, alpha=.7)
        ax.set(title=NOMBRES[clase], xlabel='Hora local de Nueva York (inicio del intervalo)', ylabel='Entradas promedio por hora')
        ax.set_xticks([0,5,9,12,18,21,23])
        ax.grid(alpha=.15)
    ejes.flat[0].legend(fontsize=9)
    fig.suptitle('Las entradas siguen perfiles distintos según vehículo y tipo de día', fontsize=15)
    fig.text(.04,.01,'Marcas: inicio Peak a las 05:00 (lunes-viernes) o 09:00 (fin de semana); fin a las 21:00. Escalas Y propias por panel.',fontsize=10)
    fig.tight_layout(rect=(0,.035,1,.96))
    fig.savefig(FIGURAS / 'perfil_horario_por_vehiculo.png', dpi=180)
    plt.close(fig)
    mapa(por_vehiculo, 'vehiculo', 'cambios_por_vehiculo.png', 'Cambio de entradas entre horas contiguas al cambio de tarifa')
    autos_cruce = cambios(datos[datos.clase_id.eq(1)], ['cruce_id'])
    guardar(autos_cruce, 'cambios_autos_por_cruce.csv')
    mapa(autos_cruce, 'cruce', 'cambios_autos_por_cruce.png', 'Autos: variación horaria alrededor del cambio de tarifa por cruce')
    # Verificación de conservación: sumar grupos recupera el total original.
    assert int(diario.crz_entries.sum()) == int(principal.crz_entries.sum())
    assert len(perfil) == 24 * 6 * 2
    assert len(por_vehiculo) == 6 * 2 * 2
    assert (por_vehiculo.dias_pareados > 0).all()
    assert all(hashlib.sha256(p.read_bytes()).hexdigest() == huellas[p.name] for p in archivos)
    autos = por_vehiculo[por_vehiculo.clase_id.eq(1)]
    lineas = ['INFORME DE INVESTIGACIÓN Y RESULTADOS DESCRIPTIVOS',
        'Proyecto: cargo por congestión de Nueva York. Preparado con Codex, 30/11/2026.',
        'Borrador técnico para revisión; no sustituye la bitácora ni las conclusiones personales de la página.', '',
        'PREGUNTA Y MODELO',
        'Se estudian diferencias de entradas alrededor de cambios horarios de tarifa, no el efecto causal de introducir el programa.',
        'Cada usuario compara el beneficio del viaje con combustible, tiempo y peaje. La congestión que provoca a otros es un costo externo.',
        'El equilibrio privado satisface beneficio marginal = costo marginal privado; el óptimo incorpora el daño marginal externo.',
        'Un impuesto pigouviano ideal internaliza ese daño en el óptimo. No se presupone que el cobro de Nueva York sea el óptimo.',
        'FHWA explica la lógica de igualar el cargo al costo impuesto a terceros para mejorar la eficiencia (fuente al final).', '',
        'CONTEXTO DOCUMENTADO',
        'MTA define Peak de 05:00 a 21:00 entre semana y de 09:00 a 21:00 sábados y domingos.',
        'Para autos con E-ZPass, la tarifa publicada es 9 dólares en Peak y 2.25 en Overnight; se cobra una vez al día.',
        'Los túneles elegibles tienen créditos durante Peak. Exenciones y descuentos hacen que la franja no equivalga al precio pagado.',
        'Taxis/FHV inscritos tienen un cargo por viaje constante entre franjas: 0.75 o 1.50 dólares según servicio.',
        'Por ello se presentan por separado; no permiten aislar el efecto del precio en otros vehículos.',
        'El catálogo MTA advierte que los conteos no permiten calcular ingresos: faltan pagos, exenciones y entradas repetidas.',
        'Solo se consultaron documentos públicos; no se descargaron ni incorporaron nuevas observaciones.', '',
        'DATOS Y AUDITORÍA',
        f"Archivo local: {len(datos):,} filas, {len(fechas)} días entre {auditoria['fecha_inicio']} y {auditoria['fecha_fin']}.",
        f"Entradas a zona en todo el archivo: {auditoria['total_entradas_zona']:,}; vías excluidas: {auditoria['total_vias_excluidas']:,} (no sumadas al resultado principal).",
        f'Días completos usados: {len(fechas_completas)}. Días de 23 horas separados: {incompletos}.',
        'Sin claves duplicadas, valores faltantes, conteos negativos ni desacuerdos con la franja publicada.',
        'La integridad interna no autentica que cada observación coincida con el sistema original de MTA; no se contrastó contra una descarga nueva.', '',
        'MÉTODO',
        'Primero se suman las entradas de cruces/clases según el grupo; después se promedian días con igual peso.',
        'Cada comparación empareja dos horas del mismo día: 04–05 frente a 05–06, 08–09 frente a 09–10 o 20–21 frente a 21–22.',
        'Variación = 100 × (promedio posterior / promedio anterior − 1). No es el promedio de porcentajes diarios.',
        'Los niveles de ambas franjas se expresan por hora observada, porque Peak y Overnight duran distinto.',
        'Lunes-viernes incluye festivos: no se dispone de calendario de feriados en los archivos.',
        'No hay aleatoriedad, regresión causal, pruebas de significancia ni estimación de elasticidad.', '',
        'RESULTADOS: AUTOS, PICKUPS Y VANS']
    cumple = 0
    for _, f in autos.iterrows():
        esperado = f.variacion_pct < 0 if f.cambio == 'Inicio Peak' else f.variacion_pct > 0
        cumple += int(esperado)
        lineas.append(f"{f.tipo_dia}, {f.cambio} ({int(f.hora_cambio):02d}:00): {f.antes_entradas_por_hora:,.2f} → {f.despues_entradas_por_hora:,.2f} entradas/h; diferencia {f.diferencia_entradas_por_hora:+,.2f}; variación {f.variacion_pct:+.2f}%; {int(f.dias_pareados)} pares. Signo previsto: {'coincide' if esperado else 'no coincide'}.")
    lineas += [f'La predicción descriptiva simple coincide en {cumple} de {len(autos)} comparaciones; eso no identifica causalidad ni refuta por sí solo la teoría ceteris paribus.', '',
        'RESULTADOS POR VEHÍCULO (variación porcentual)']
    for _, f in por_vehiculo.iterrows():
        lineas.append(f'{f.vehiculo} | {f.tipo_dia} | {f.cambio}: {f.variacion_pct:+.2f}%')
    lineas += ['', 'ROBUSTEZ DESCRIPTIVA EN AUTOS']
    for archivo, etiqueta in [('sensibilidad_dos_horas.csv','Ventanas de dos horas'),
                              ('sensibilidad_todos_los_dias.csv','Incluyendo días de 23 horas'),
                              ('sensibilidad_por_ano.csv','Separación por año')]:
        t = pd.read_csv(SALIDA / archivo)
        for _, f in t[t.clase_id.eq(1)].iterrows():
            ano = f" | {int(f.ano)}" if 'ano' in t else ''
            lineas.append(f'{etiqueta}{ano} | {f.tipo_dia} | {f.cambio}: {f.variacion_pct:+.2f}% ({int(f.dias_pareados)} días).')
    lineas += ['', 'LÍMITES Y EXPLICACIONES ALTERNATIVAS',
        'La demanda también cambia con la hora: trabajo, escuela, ocio y reparto pueden explicar los saltos sin atribuirlos al peaje.',
        'La comparación anual usa periodos calendario distintos; no representa una estimación limpia del cambio entre años.',
        'Faltan datos previos al programa, un contrafactual, clima, festivos, ingresos y decisiones individuales.',
        'Entradas no son personas ni vehículos únicos. El archivo horario no distingue explícitamente la hora repetida de otoño.',
        'No permite medir congestión efectiva, contaminación, bienestar, recaudación, elasticidad o el peaje óptimo.',
        'Grupos pequeños pueden mostrar porcentajes grandes sobre bases reducidas; consultar niveles y pares en los CSV.',
        'Un cambio de signo al ampliar la ventana indica sensibilidad a la elección de horas.', '', 'FUENTES CONSULTADAS (30/11/2026)']
    lineas += [f'{nombre}: {url}' for nombre, url in FUENTES.items()]
    lineas += ['', 'ARCHIVOS Y REPRODUCCIÓN',
        'Desde la raíz: python analisis/analizar_congestion.py',
        'Dependencias: las incluidas en requirements.txt. Versiones usadas y huellas SHA-256: resultados/auditoria.json.',
        'CSV de resultados en analisis/resultados; tres figuras en sitio/figuras. El script no modifica datos, bitácora o página.',
        'cambios_por_cruce_y_vehiculo.csv contiene todas las combinaciones; cambios_autos_por_cruce.csv respalda su figura.',
        'PASOS DEL CÓDIGO: validar datos; formar grupos; emparejar horas; calcular métricas; exportar tablas; dibujar figuras; escribir este informe.', '',
        'PREGUNTAS PARA LA DEFENSA',
        '1. ¿Por qué se suman los cruces antes de promediar días y por qué no se comparan totales brutos de franjas de distinta duración?',
        '2. Si las entradas suben al comenzar Peak, ¿qué explicación alternativa ofrece la demanda de viajes y qué falta para atribuirlo al precio?', '',
        'PENDIENTES DEL ESTUDIANTE: confirmar nombre y especificación; revisión real de un compañero; escribir bitácora y conclusiones de la página; publicar y practicar defensa.']
    (SALIDA / 'informe_investigacion_y_analisis.txt').write_text('\n'.join(lineas) + '\n', encoding='utf-8-sig')
    print(json.dumps({'dias_completos':len(fechas_completas), 'filas':len(datos),
        'prediccion_autos_coincidencias':cumple, 'comparaciones_autos':len(autos),
        'informe':str(SALIDA / 'informe_investigacion_y_analisis.txt')}, ensure_ascii=False))

if __name__ == '__main__':
    ejecutar()
