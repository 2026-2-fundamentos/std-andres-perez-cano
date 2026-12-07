from pathlib import Path
import pandas as pd
import numpy as np

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ACTIVITY_DIR / "data" 
SUBMISSION_DIR = ACTIVITY_DIR / "submission" 

def cliente(df_total):
  cliente = df_total[["client_id", "age", "job", "marital", "education", "credit_default", "mortgage"]].copy()
  cliente['job'] = cliente['job'].str.replace('.', '', regex=False)
  cliente['job'] = cliente['job'].str.replace('-', '_', regex=False)
  cliente['education'] = cliente['education'].str.replace('.', '_', regex=False)
  cliente['education'] = cliente['education'].replace('unknown', np.nan)
  mapeo = {'yes': 1, 'no': 0, 'unknown': 0}
  for col in ['credit_default', 'mortgage']:
      cliente[col] = cliente[col].map(mapeo)
  cliente.to_csv(SUBMISSION_DIR / "client.csv", sep=",", index=False)
  return cliente

def campaña(df_total):
  campaña = df_total[["client_id", "number_contacts", "contact_duration", "previous_campaign_contacts", "previous_outcome", "campaign_outcome"]].copy()
  mapeo = {'success': 1, 'nonexistent': 0, 'failure': 0}
  for col in ['previous_outcome']:
      campaña[col] = campaña[col].map(mapeo)
  mapeo2 = {'yes': 1, 'no': 0}
  for col in ['campaign_outcome']:
      campaña[col] = campaña[col].map(mapeo2)
  fecha = df_total[["month", "day"]].copy()
  fecha_str = "2022-" + fecha['month'].astype(str) + "-" + fecha['day'].astype(str)
  campaña['last_contact_date'] = pd.to_datetime(fecha_str, format='%Y-%b-%d').dt.strftime('%Y-%m-%d')
  campaña.to_csv(SUBMISSION_DIR / "campaign.csv", sep=",", index=False)
  return campaña

def economico(df_total):
  economico = df_total[["client_id", "cons_price_idx", "euribor_three_months"]].copy()
  economico.to_csv(SUBMISSION_DIR / "economics.csv", sep=",", index=False)
  return economico

def clean_campaign_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Los datos de una campaña de mercadeo bancario llegaron repartidos en diez
    archivos comprimidos, `data/bank-marketing-campaing-*.csv.gz`, con
    información mezclada del cliente, de la campaña y del contexto económico.
    Su tarea es leerlos directamente desde los archivos comprimidos, sin
    descomprimirlos a mano, y separarlos en tres tablas limpias.

    Guarde cada tabla como un CSV sin comprimir en `submission/`, sin el índice
    de Pandas y con las columnas en el orden indicado:

    1. `client.csv`: `client_id`, `age`, `job`, `marital`, `education`,
       `credit_default` y `mortgage`.
       - En `job`, elimine los puntos y cambie los guiones por guiones bajos.
       - En `education`, cambie los puntos por guiones bajos y deje el valor
         `unknown` como faltante.
       - En `credit_default` y `mortgage`, escriba 1 si el valor es `yes` y 0
         en cualquier otro caso.

    2. `campaign.csv`: `client_id`, `number_contacts`, `contact_duration`,
       `previous_campaign_contacts`, `previous_outcome`, `campaign_outcome` y
       `last_contact_date`.
       - En `previous_outcome`, escriba 1 si el valor es `success` y 0 en
         cualquier otro caso.
       - En `campaign_outcome`, escriba 1 si el valor es `yes` y 0 en
         cualquier otro caso.
       - Construya `last_contact_date` a partir de las columnas `month` y
         `day`, usando el año 2022 y el formato `AAAA-MM-DD`.

    3. `economics.csv`: `client_id`, `cons_price_idx` y
       `euribor_three_months`.

    La función también debe retornar las tres tablas, en el orden `client`,
    `campaign` y `economics`.

    Ejemplo del formato de `campaign.csv`:

        client_id,number_contacts,contact_duration,...,last_contact_date
        0,1,261,...,2022-05-13
        ...
    """

    dfs = [pd.read_csv(DATA_DIR /f"bank-marketing-campaing-{i}.csv.gz") for i in range(10)]
    df_total = pd.concat(dfs, ignore_index=True)

    return cliente(df_total), campaña(df_total), economico(df_total)
