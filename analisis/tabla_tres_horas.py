"""Calcula entradas de autos por bloques de tres horas desde los CSV originales."""
import csv
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "analisis" / "resultados"


def main():
    cobertura = defaultdict(Counter)
    entradas = defaultdict(Counter)
    with (RAIZ / "datos" / "mta_entradas_por_hora.csv").open(encoding="utf-8-sig", newline="") as archivo:
        for fila in csv.DictReader(archivo):
            fecha = fila["toll_date"]
            hora = int(fila["hour_of_day"])
            cobertura[fecha][hora] += 1
            if fila["clase_id"] == "1":
                entradas[fecha][hora // 3] += int(fila["crz_entries"])

    # Mismo criterio de cobertura de la especificacion: 24 horas, 72 filas por hora.
    dias = {fecha for fecha, horas in cobertura.items()
            if set(horas) == set(range(24)) and all(n == 72 for n in horas.values())}
    grupos = {"Lunes a viernes": [], "Fin de semana": []}
    for fecha in sorted(dias):
        tipo = "Lunes a viernes" if date.fromisoformat(fecha).weekday() < 5 else "Fin de semana"
        grupos[tipo].append(fecha)

    resultados = []
    for tipo, fechas in grupos.items():
        anterior = None
        for bloque in range(8):
            promedio = sum(entradas[fecha][bloque] for fecha in fechas) / len(fechas)
            cambio = None if anterior in (None, 0) else 100 * (promedio / anterior - 1)
            resultados.append({"tipo_dia": tipo, "horario": f"{bloque * 3:02d}:00-{(bloque + 1) * 3:02d}:00",
                               "dias": len(fechas), "promedio_entradas_bloque": promedio,
                               "cambio_porcentual": cambio})
            anterior = promedio

    SALIDA.mkdir(parents=True, exist_ok=True)
    with (SALIDA / "entradas_autos_tres_horas.csv").open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(resultados[0]))
        escritor.writeheader()
        for fila in resultados:
            escritor.writerow({clave: ("" if valor is None else f"{valor:.2f}" if isinstance(valor, float) else valor)
                               for clave, valor in fila.items()})

    texto = ["# Entradas de autos por bloques de tres horas", "",
             "Autos, pickups y vans; suma de los 12 cruces, usando crz_entries. Se excluyen las entradas a vias excluidas.", "",
             "Cobertura: 5 de enero de 2025 a 21 de noviembre de 2026. Muestra de dias completos: "
             f"{len(dias)} ({len(grupos['Lunes a viernes'])} de lunes a viernes y {len(grupos['Fin de semana'])} de fin de semana). "
             "Lunes a viernes incluye festivos. Horas locales de Nueva York.", "",
             "Cada porcentaje compara las entradas promedio por bloque con las del bloque inmediatamente anterior del mismo tipo de dia: "
             "100 x (promedio del bloque actual / promedio del bloque anterior - 1). Cada fecha tiene igual peso. "
             "El bloque inicial no se compara con el dia anterior. Los intervalos incluyen la hora inicial y excluyen la final.", "",
             "| Horario | Entradas promedio: lunes a viernes | Cambio | Entradas promedio: fin de semana | Cambio |",
             "|---|---:|---:|---:|---:|"]
    for bloque in range(8):
        semana, fin = resultados[bloque], resultados[8 + bloque]
        def porcentaje(valor):
            return "Base inicial" if valor is None else f"{valor:+.2f}%"
        texto.append(f"| {semana['horario']} | {semana['promedio_entradas_bloque']:,.2f} | "
                     f"{porcentaje(semana['cambio_porcentual'])} | {fin['promedio_entradas_bloque']:,.2f} | "
                     f"{porcentaje(fin['cambio_porcentual'])} |")
    texto += ["", "Son variaciones descriptivas de entradas observadas, utilizadas como indicador del flujo de trafico. "
              "No son cambios del impuesto, elasticidades ni efectos causales del peaje. "
              "Los bloques de tres horas no coinciden necesariamente con los cambios de tarifa.", "",
              "Fuente: datos/mta_entradas_por_hora.csv del repositorio; descripcion en datos/README.md.", "",
              "Reproduccion desde la raiz, con Python 3.11 o posterior (biblioteca estandar):", "",
              "```powershell", "python analisis/tabla_tres_horas.py", "```", ""]
    destino = SALIDA / "entradas_autos_tres_horas.md"
    destino.write_text("\n".join(texto), encoding="utf-8")
    print(destino.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
