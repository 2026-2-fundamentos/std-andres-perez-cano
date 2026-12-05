from pathlib import Path
import pandas as pd
import json

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ACTIVITY_DIR / "data" / "ventas.csv.gz"
SUBMISSION_DIR = ACTIVITY_DIR / "submission" / "data_quality_report.json"

def main():
    """
    Antes de limpiar o analizar un conjunto de datos, un analista debe
    documentar qué problemas tiene. En este laboratorio usted no va a limpiar
    `data/ventas.csv.gz`: va a construir un reporte de calidad que deje evidencia
    de sus problemas, tal como están en el archivo.

    Lea `data/ventas.csv.gz` sin modificar sus valores. Para trabajar con los
    encabezados, normalícelos: páselos a minúsculas, elimine los espacios al
    inicio y al final (y cualquier marca BOM) y reemplace los espacios
    internos por `_`. Las columnas requeridas son `supplier_id`, `supplier`,
    `country`, `city`, `purchase_date`, `amount`, `discount`, `weight`,
    `units`, `unit_price` y `contact_email`.

    Escriba el reporte en `submission/data_quality_report.json` con estas
    claves:

    - `row_count`: cantidad de filas de datos.
    - `column_count`: cantidad de columnas.
    - `missing_required_columns`: lista ordenada de columnas requeridas que no
      están en el archivo.
    - `unexpected_columns`: lista ordenada de columnas del archivo que no son
      requeridas.
    - `duplicate_row_count`: cantidad de filas idénticas a una fila anterior.
    - `duplicate_supplier_id_row_count`: cantidad de filas cuyo `supplier_id`
      aparece más de una vez (cuente todas esas filas, no solo las
      repetidas).
    - `missing_value_count_by_column`: diccionario con la cantidad de valores
      faltantes de cada columna. Considere faltantes las celdas vacías y las
      que contienen `N/A`.
    - `invalid_email_count`: cantidad de valores de `contact_email` que no
      tienen la forma `usuario@dominio.extension`.
    - `invalid_unit_count`: cantidad de valores numéricos de `units` que no son
      enteros positivos. Los valores faltantes no se cuentan aquí.
    - `country_values`: lista ordenada de los valores distintos de `country`,
      escritos exactamente como aparecen en el archivo.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "row_count": 103,
          "column_count": 11,
          "missing_required_columns": [],
          ...
          "country_values": [" Colombia ", "CO", ...]
        }
    """
    df = pd.read_csv(DATA_DIR,dtype=str, keep_default_na=False)

    #Normalizacion encabezados
    encabezados = df.columns.str.lower()
    encabezados = encabezados.str.strip("\ufeff ")
    encabezados = encabezados.str.replace(" ", "_")
  
    df.columns = encabezados 
  
    required_cols = {
      "supplier_id",
      "supplier",
      "country",
      "city",
      "purchase_date",
      "amount",
      "discount",
      "weight",
      "units",
      "unit_price",
      "contact_email",
    }
    actual_cols = set(df.columns)
    #  lista ordenada de columnas requeridas que no están en el archivo.
    missing_required = sorted(required_cols - actual_cols)
    #  lista ordenada de columnas del archivo que no son requeridas.
    unexpected = sorted(actual_cols - required_cols)
  
    patron_email = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
  
    es_valido = df["contact_email"].str.match(patron_email, na=False)
    no_faltantes = ~df["units"].str.strip().isin(["", "N/A"])
    numeros = pd.to_numeric(df.loc[no_faltantes, "units"], errors="coerce")
    es_entero_positivo = numeros.notna() & (numeros > 0) & (numeros % 1 == 0)
  
    cosas = {"row_count": df.shape[0], 
       "column_count": df.shape[1], 
       "missing_required_columns": missing_required,
       "unexpected_columns": unexpected,
       "duplicate_row_count": int(df.duplicated().sum()),
       "duplicate_supplier_id_row_count": int(df.duplicated(subset=["supplier_id"], keep=False).sum()),
       "missing_value_count_by_column": df.isin(["", "N/A"]).sum().to_dict(),
       "invalid_email_count": int((~es_valido).sum()),
       "invalid_unit_count": int((~es_entero_positivo).sum()),
       "country_values": sorted(df["country"].unique().tolist())}
    
    SUBMISSION_DIR.parent.mkdir(parents=True, exist_ok=True)
    # 2. Crea y guarda el archivo JSON
    with open(SUBMISSION_DIR, "w", encoding="utf-8") as archivo:
      json.dump(cosas, archivo, indent=4, ensure_ascii=False)
  
    return cosas
      
