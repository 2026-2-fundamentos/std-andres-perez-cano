import pandas as pd
import numpy as np
from pathlib import Path

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DATA_DIR1 = ACTIVITY_DIR / "data" / "historical_requests_web.csv.gz"
DATA_DIR2 = ACTIVITY_DIR / "data" / "historical_requests_letter.csv.gz"
PUBLISHED_FILE1 = ACTIVITY_DIR / "submission" / "channel_summary.csv"
PUBLISHED_FILE2 = ACTIVITY_DIR / "submission" / "yearly_summary.csv"
PUBLISHED_FILE3 = ACTIVITY_DIR / "submission" / "entry_day_summary.csv"

def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una entidad pública recibe peticiones, quejas, reclamos y sugerencias
    (PQRS) por dos canales, la página web y las cartas, y la ley le da 15 días
    hábiles para responder cada una. Su tarea es medir si la entidad cumple
    ese plazo.

    Los archivos `data/historical_requests_web.csv.gz` y
    `data/historical_requests_letter.csv.gz` tienen una fila por solicitud
    recibida entre 2016 y 2021 por cada canal, con su identificador
    (`record_id`), la fecha de entrada (`in_date`), el día de la semana de
    entrada (`day_name`) y la fecha de respuesta (`out_date`). Si `out_date`
    está vacía, la solicitud todavía no ha sido respondida.

    Tenga en cuenta lo siguiente:

    - Algunas solicitudes aparecen repetidas: elimine las filas idénticas
      dentro de cada canal, para contar cada solicitud una sola vez. Las
      filas sin `record_id` son solicitudes válidas.
    - Llame `letter` al canal de las cartas y `web` al de la página web.
    - Los días hábiles de respuesta son los días de lunes a viernes
      posteriores a la fecha de entrada, hasta la fecha de respuesta
      incluida. Por ejemplo, una solicitud que entra un viernes y se responde
      el lunes siguiente tardó 1 día hábil. No considere los festivos.
    - Los días calendario de respuesta son la diferencia entre la fecha de
      respuesta y la de entrada.
    - Una solicitud cumple el plazo si fue respondida en 15 días hábiles o
      menos. Una solicitud pendiente no ha cumplido el plazo.
    - `on_time_rate` es la proporción de solicitudes que cumplen el plazo,
      sobre el total de solicitudes, incluidas las pendientes.
    - Las medianas de días se calculan solamente con las solicitudes
      respondidas.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `channel_summary.csv`, con una fila por canal, en orden alfabético:
       `channel`, `requests`, `answered`, `pending`,
       `median_business_days` y `on_time_rate`.

    2. `yearly_summary.csv`, con una fila por año de entrada y canal,
       ordenada por año y luego por canal: `year`, `channel`, `requests`,
       `pending` y `on_time_rate`.

    3. `entry_day_summary.csv`, con una fila por día de entrada, de lunes a
       domingo, con los dos canales juntos: `day_name`, `requests`,
       `median_calendar_days` y `median_business_days`.

    Observe en el tercer archivo cómo cambia la lectura del tiempo de
    respuesta según se cuenten días calendario o días hábiles.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `channel_summary.csv`:

        channel,requests,answered,pending,median_business_days,on_time_rate
        letter,28138,...
        ...
    """
    #Originales
    web = pd.read_csv(DATA_DIR1)
    web = web.drop_duplicates()
    web["channel"] = "web"
    
    letter = pd.read_csv(DATA_DIR2)
    letter = letter.drop_duplicates()
    letter["channel"] = "letter"
    
    df_unido = pd.concat([web, letter], ignore_index=True)
    
    df_unido["in_date"] = pd.to_datetime(df_unido["in_date"]).dt.normalize()
    df_unido["out_date"] = pd.to_datetime(df_unido["out_date"]).dt.normalize()
    
    validas = df_unido["in_date"].notna() & df_unido["out_date"].notna()
    
    df_unido["business_days"] = np.where(
        validas,
        np.busday_count(
            (df_unido["in_date"] + pd.Timedelta(days=1)).fillna(pd.Timestamp("1970-01-01")).values.astype("datetime64[D]"),
            (df_unido["out_date"] + pd.Timedelta(days=1)).fillna(pd.Timestamp("1970-01-01")).values.astype("datetime64[D]")
        ),
        np.nan
    )
    df_unido["year"] = df_unido["in_date"].dt.year
    df_unido["calendar_days"] = (df_unido["out_date"] - df_unido["in_date"]).dt.days
    
    #Primer archivo
    channel_summary = (
        df_unido
        .groupby("channel", as_index=False)
        .agg(
            requests=("channel", "count"),
            answered=("out_date", "count"),
            pending=("out_date", lambda x: x.isna().sum()),
            median_business_days=("business_days", "median"),
            on_time_rate=("business_days", lambda s: (s <= 15).mean())
        )
    )
    channel_summary.to_csv(PUBLISHED_FILE1, index=False)
    
    #Segundo
    yearly_summary = (df_unido.assign(
            year=lambda df: pd.to_datetime(df["in_date"]).dt.year)
    .groupby(["year", "channel"], as_index=False)
    .agg(
        requests=("channel", "count"),
        pending=("out_date", lambda x: x.isna().sum()),
        on_time_rate=("business_days", lambda s: (s <= 15).mean())
    ))
    yearly_summary.to_csv(PUBLISHED_FILE2, index=False)
    
    #Tercero
    entry_day_summary = (
        df_unido
        .groupby("day_name", as_index=False)
        .agg(
            requests=("channel", "count"),
            median_calendar_days=("calendar_days", "median"),
            median_business_days=("business_days", "median")
        )
    )
    orden_dias = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    
    entry_day_summary["day_name"] = pd.Categorical(entry_day_summary["day_name"], categories=orden_dias, ordered=True)
    entry_day_summary = entry_day_summary.sort_values("day_name").reset_index(drop=True)
    
    entry_day_summary.to_csv(PUBLISHED_FILE3, index=False)

    return channel_summary, yearly_summary, entry_day_summary
