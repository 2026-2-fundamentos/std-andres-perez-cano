from pathlib import Path
import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ACTIVITY_DIR / "data" / "solicitudes_de_credito.csv.gz"
SUBMISSION_DIR = ACTIVITY_DIR / "submission" / "solicitudes_de_credito.csv"

def pregunta_01():
    """
    El archivo `data/solicitudes_de_credito.csv.gz` contiene las solicitudes de
    un programa de crédito, pero llegó sucio: tiene una columna de índice que
    no pertenece a los datos, registros duplicados, registros incompletos y
    valores que representan lo mismo escritos de formas distintas en los
    campos de texto, las fechas, el estrato y el monto.

    Su tarea es limpiarlo y guardar el resultado en
    `submission/solicitudes_de_credito.csv`, usando punto y coma (`;`) como
    separador y sin el índice de Pandas.

    El archivo limpio debe cumplir lo siguiente:

    - Contiene solamente las nueve columnas `sexo`, `tipo_de_emprendimiento`,
      `idea_negocio`, `barrio`, `estrato`, `comuna_ciudadano`,
      `fecha_de_beneficio`, `monto_del_credito` y `línea_credito`, en ese
      orden.
    - Los campos de texto están en minúsculas y sus palabras separadas por
      espacios.
    - `estrato` y `monto_del_credito` son números enteros, sin símbolos ni
      separadores de miles.
    - Todas las fechas de `fecha_de_beneficio` usan un mismo formato, por
      ejemplo `AAAA-MM-DD`.
    - No hay registros incompletos. La única excepción es
      `comuna_ciudadano`: sus valores faltantes son parte de los datos
      originales y deben conservarse.
    - No hay registros duplicados.

    Ejemplo del formato del archivo:

        sexo;tipo_de_emprendimiento;idea_negocio;barrio;estrato;...
        femenino;comercio;almacen de ropa en;los cerros el vergel;2;...
        ...
    """
    df = pd.read_csv(DATA_DIR, sep=";", dtype=str)
    df = df.drop(columns=["Unnamed: 0"])
  
    columnas = [
        "sexo",
        "tipo_de_emprendimiento",
        "idea_negocio",
        "barrio",
        "línea_credito",
    ]
  
    # 1. Limpieza completa de textos (minúsculas, guiones, espacios múltiples y bordes)
    df[columnas] = df[columnas].apply(
        lambda col: col.str.lower()
        .str.replace("_", " ", regex=False)
        .str.replace("-", " ", regex=False)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )
  
    # 2. Unificación de fechas (incluyendo %d-%m-%Y por si hay guiones)
    s_fechas = df["fecha_de_beneficio"].astype(str).str.strip()
    fechas = pd.to_datetime(s_fechas, format="%d/%m/%Y", errors="coerce")
    for fmt in ["%d-%m-%Y", "%Y-%m-%d", "%Y/%m/%d"]:
      fechas = fechas.fillna(pd.to_datetime(s_fechas, format=fmt, errors="coerce"))
    df["fecha_de_beneficio"] = fechas.dt.strftime("%Y-%m-%d")
  
    # 3. Conversión de números enteros
    df["estrato"] = df["estrato"].astype(str).str.strip().astype(int)
    df["monto_del_credito"] = (
        df["monto_del_credito"]
        .astype(str)
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.strip()
        .astype(float)
        .astype(int)
    )
  
    # 4. Eliminar nulos (excepto en comuna_ciudadano) y duplicados al final
    columnas_a_revisar = [col for col in df.columns if col != "comuna_ciudadano"]
    df = df.dropna(subset=columnas_a_revisar)
    df = df.drop_duplicates()
  
    df.to_csv(SUBMISSION_DIR, sep=";", index=False)
  
    return df
