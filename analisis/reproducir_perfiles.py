"""Reproduce analisis, perfiles y sitio con los datos locales del curso."""
from analizar_congestion import ejecutar
from grafica_objetivo import main as grafica_objetivo
from tabla_tres_horas import main as tabla_tres_horas
from construir_sitio_congestion import main as construir_sitio


if __name__ == '__main__':
    ejecutar()
    grafica_objetivo()
    tabla_tres_horas()
    construir_sitio()
