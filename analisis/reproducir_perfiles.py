"""Reproduce analisis, perfiles y sitio con los datos locales del curso."""
from analizar_congestion import ejecutar
from tendencia_temporal import main as tendencia_temporal
from estacionalidad import main as estacionalidad
from temporalidad_mensual import main as temporalidad_mensual
from composicion_datos import main as composicion_datos
from mapa_cruces import main as mapa_cruces
from grafica_objetivo import main as grafica_objetivo
from tabla_tres_horas import main as tabla_tres_horas
from construir_sitio_congestion import main as construir_sitio


if __name__ == '__main__':
    ejecutar()
    temporalidad_mensual()
    tendencia_temporal()
    estacionalidad()
    composicion_datos()
    mapa_cruces()
    grafica_objetivo()
    tabla_tres_horas()
    construir_sitio()
