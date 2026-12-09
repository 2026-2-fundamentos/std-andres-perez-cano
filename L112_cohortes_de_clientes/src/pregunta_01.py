import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import seaborn as sns

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ACTIVITY_DIR / "data" / "sales.csv.gz"
PUBLISHED_FILE1 = ACTIVITY_DIR / "submission" / "cohort_retention.csv"
PUBLISHED_FILE2 = ACTIVITY_DIR / "submission" / "cohort_retention_heatmap.png"

def build_cohort_analysis() -> pd.DataFrame:
    """
    Una tienda quiere saber si sus clientes vuelven a comprar después de su
    primera compra. Para responder, agrupe a los clientes en cohortes según
    el mes de su primera compra y mida, mes a mes, qué proporción de cada
    cohorte vuelve a comprar. Use `data/sales.csv.gz`, que tiene una fila por
    orden con su cliente (`CustomerID`) y su fecha (`OrderDate`).

    Use estas definiciones:

    - `cohort_month`: el mes de la primera compra del cliente, escrito como
      `AAAA-MM`.
    - `period_index`: los meses transcurridos desde `cohort_month`; es 0 en el
      mes de la primera compra, 1 en el mes siguiente, y así sucesivamente.
    - `active_customers`: la cantidad de clientes distintos de la cohorte que
      compraron en ese período.
    - `cohort_size`: la cantidad de clientes de la cohorte, es decir, sus
      clientes activos en el período 0.
    - `retention_rate`: `active_customers` sobre `cohort_size`.

    Genere dos archivos en `submission/`:

    1. `cohort_retention.csv`, sin el índice de Pandas, con las columnas
       `cohort_month`, `period_index`, `active_customers`, `cohort_size` y
       `retention_rate`, y una fila por cada combinación cohorte–período
       observada, ordenadas por cohorte y período.

    2. `cohort_retention_heatmap.png`, un mapa de calor de `retention_rate`
       con una fila por cohorte (eje vertical) y una columna por período
       (eje horizontal). Muestre los valores como porcentajes. Los períodos
       que todavía no se pueden observar para una cohorte no significan
       retención cero: déjelos vacíos en el mapa.

    La función también debe retornar la tabla de retención.

    Ejemplo del formato de `cohort_retention.csv`:

        cohort_month,period_index,active_customers,cohort_size,retention_rate
        2022-01,0,100,100,1.0
        2022-01,1,26,100,0.26
        ...
    """
    #Original
    sales = pd.read_csv(DATA_DIR)

    #DF
    sales["OrderDate"] = pd.to_datetime(sales["OrderDate"])
    order_month = sales["OrderDate"].dt.to_period("M")
    
    sales["cohort_month"] = (
        sales.groupby("CustomerID")["OrderDate"]
        .transform("min")
        .dt.to_period("M")
    )
    
    sales["period_index"] = (order_month - sales["cohort_month"]).apply(lambda x: x.n)
    
    cohort_retention = (
        sales.groupby(["cohort_month", "period_index"], as_index=False)["CustomerID"]
        .nunique()
        .rename(columns={"CustomerID": "active_customers"})
    )
    
    cohort_sizes = (
        cohort_retention[cohort_retention["period_index"] == 0]
        .set_index("cohort_month")["active_customers"]
    )
    cohort_retention["cohort_size"] = cohort_retention["cohort_month"].map(cohort_sizes)
    
    cohort_retention["retention_rate"] = (
        cohort_retention["active_customers"] / cohort_retention["cohort_size"]
    )
    
    cohort_retention = cohort_retention.sort_values(["cohort_month", "period_index"])
    cohort_retention.to_csv(PUBLISHED_FILE1, index=False)

    #PNG
    retention_matrix = cohort_retention.pivot(
        index="cohort_month",
        columns="period_index",
        values="retention_rate"
    )
    
    retention_matrix.index = retention_matrix.index.astype(str)
    
    plt.figure(figsize=(12, 8))
    
    ax = sns.heatmap(
        retention_matrix,
        annot=True,          
        fmt=".1%",           
        cmap="Blues",        
        vmin=0.0,            
        vmax=1.0,            
        cbar_kws={"label": "Tasa de retención"}
    )
    
    plt.title("Retención de Clientes por Cohorte", fontsize=14, pad=15)
    plt.xlabel("Período (Meses desde la primera compra)", fontsize=11)
    plt.ylabel("Cohorte (Mes de primera compra)", fontsize=11)
    plt.yticks(rotation=0)   
    plt.tight_layout()
    plt.savefig(PUBLISHED_FILE2, dpi=300)
    plt.close()
    
    return cohort_retention
