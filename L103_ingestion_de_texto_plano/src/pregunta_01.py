import pandas as pd
from pathlib import Path

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = ACTIVITY_DIR / "data" / "clusters_report.txt"
def pregunta_01():
    """
    El archivo `data/clusters_report.txt` es un reporte de clústeres de
    palabras clave pensado para ser leído por una persona, no por un programa:
    los encabezados ocupan varias líneas, las columnas están alineadas con
    espacios y la lista de palabras clave de un clúster continúa en las líneas
    siguientes.

    Su tarea es convertir ese reporte en un DataFrame de Pandas con una fila
    por clúster y las columnas:

    - `cluster`: número del clúster, como entero.
    - `cantidad_de_palabras_clave`: como entero.
    - `porcentaje_de_palabras_clave`: como número decimal; por ejemplo, el
      texto `15,9 %` debe quedar como `15.9`.
    - `principales_palabras_clave`: todas las palabras clave del clúster en un
      solo texto, separadas por una coma y un único espacio.

    Retorne el DataFrame.

    Ejemplo del formato de la respuesta (se omite la última columna):

           cluster  cantidad_de_palabras_clave  porcentaje_de_palabras_clave
        0        1                         105                          15.9
        1        2                         102                          15.4
        ...
    """
    bloque_actual = []
    df = pd.DataFrame(columns=['cluster', 'cantidad_de_palabras_clave', 'porcentaje_de_palabras_clave', 'principales_palabras_clave'])

    with INPUT_FILE.open("r", encoding="utf-8") as archivo:
      for i, linea in enumerate(archivo):
        if i >= 4:
          linea_limpia = linea.strip()

          if linea_limpia:
                bloque_actual.append(linea_limpia)
          else:
                if bloque_actual:
                    primero = bloque_actual[0].split(maxsplit=4)
                    lista = [" ".join(primero[-1].split())]
                    for linea in bloque_actual[1:]:
                       linea = linea.rstrip(".")
                       item_limpio = " ".join(linea.split())
                       lista.append(item_limpio)            
                    texto = " ".join(lista)
                    df.loc[len(df)] = [
                    int(primero[0]),
                    int(primero[1]),
                    float(primero[2].replace(',', '.')),
                    texto,
                    ]
                    bloque_actual = []

    return df
    
