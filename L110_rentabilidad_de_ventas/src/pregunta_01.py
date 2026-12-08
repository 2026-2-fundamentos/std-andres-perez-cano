import pandas as pd
from pathlib import Path

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ACTIVITY_DIR / "data" / "superstore_orders.csv.gz"
PUBLISHED_FILE1 = ACTIVITY_DIR / "submission" / "profitability_summary.csv"
PUBLISHED_FILE2 = ACTIVITY_DIR / "submission" / "discount_summary.csv"
PUBLISHED_FILE3 = ACTIVITY_DIR / "submission" / "priority_segments.csv"


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una cadena de suministros de oficina vende mucho, pero la gerencia
    sospecha que parte de esas ventas no deja utilidad. El archivo
    `data/superstore_orders.csv.gz` tiene una fila por línea de pedido, con
    el número de pedido (`Order ID`), las ventas (`Sales`), la utilidad
    (`Profit`), el descuento aplicado (`Discount`, como proporción), el
    segmento del cliente (`Customer Segment`) y la categoría del producto
    (`Product Category`). Una utilidad negativa significa que la línea se
    vendió con pérdida.

    Use estas definiciones:

    - Margen (`profit_margin`): utilidad sobre ventas.
    - Línea con pérdida: una línea cuya utilidad es negativa.
    - `loss_line_rate`: la proporción de líneas con pérdida.
    - `lost_profit`: la suma de las pérdidas de las líneas con pérdida,
      escrita como número positivo.
    - Rango de descuento (`discount_band`): `0%` si no hubo descuento,
      `1%-5%` si fue mayor que 0 y hasta 5 %, `6%-10%` si fue mayor que 5 % y
      hasta 10 %, y `más de 10%` en otro caso.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `profitability_summary.csv`, con una sola fila: `lines` (cantidad de
       líneas), `orders` (pedidos distintos), `sales`, `profit`,
       `profit_margin`, `loss_lines` (cantidad de líneas con pérdida),
       `loss_line_rate` y `lost_profit`.

    2. `discount_summary.csv`, con una fila por rango de descuento, en el
       orden en que se definieron arriba: `discount_band`, `lines`, `sales`,
       `profit`, `profit_margin`, `loss_line_rate` y `lost_profit`.

    3. `priority_segments.csv`, con los cinco segmentos segmento–categoría
       que más utilidad pierden: `Customer Segment`, `Product Category`,
       `lines`, `sales`, `profit`, `profit_margin` y `lost_profit`. Considere
       solamente segmentos con al menos 100 líneas y ordénelos por
       `lost_profit` de mayor a menor.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `discount_summary.csv`:

        discount_band,lines,sales,profit,profit_margin,loss_line_rate,...
        0%,166,170539.05,29472.3789,0.1728,0.488,...
        ...
    """
    #Original
    df = pd.read_csv(DATA_DIR,sep=";")
    df["Sales"] = df["Sales"].str.replace(",", ".")
    df['Sales'] = pd.to_numeric(df['Sales'], errors='coerce')
    df["Profit"] = df["Profit"].str.replace(",", ".")
    df['Profit'] = pd.to_numeric(df['Profit'], errors='coerce')
    df["Discount"] = df["Discount"].str.replace(",", ".")
    df['Discount'] = pd.to_numeric(df['Discount'], errors='coerce') 
    
    #Primer DF
    profitability_summary = pd.DataFrame(columns=["lines", "orders", "sales", "profit", "profit_margin", "loss_lines", "loss_line_rate", "lost_profit"])
    profitability_summary.loc[0] = [int(df.shape[0]), int(df['Order ID'].nunique()),
    df['Sales'].sum(), df['Profit'].sum(), df['Profit'].sum() / df['Sales'].sum(), sum(df['Profit'] < 0), sum(df['Profit'] < 0) / df.shape[0],
    abs(df[df['Profit'] < 0]['Profit'].sum())]
    profitability_summary.to_csv(PUBLISHED_FILE1, index=False)

    #Segundo DF
    discount_summary = pd.DataFrame(columns=["discount_band", "lines", "sales", "profit", "profit_margin", "loss_line_rate", "lost_profit"])
    discount_summary.loc[len(discount_summary)] = ["0%", sum((df['Discount'] == 0)), df[df['Discount'] == 0]['Sales'].sum(),
                                                   df[df['Discount'] == 0]['Profit'].sum(),
                                                  (df[df['Discount'] == 0]['Profit'].sum())/(df[df['Discount'] == 0]['Sales'].sum()),
                                                   sum((df[df['Discount'] == 0]['Profit'] < 0) / sum(df['Discount'] == 0)),
                                                   abs(df[df['Discount'] == 0]['Profit'][df[df['Discount'] == 0]['Profit'] < 0].sum())
                                                   ]
    discount_summary.loc[len(discount_summary)] = ["1%-5%", sum(((df['Discount'] > 0) & (df['Discount'] <= 0.05))),
                                                   df[(df['Discount'] > 0) & (df['Discount'] <= 0.05)]['Sales'].sum(),
                                                   df[(df['Discount'] > 0) & (df['Discount'] <= 0.05)]['Profit'].sum(),
                    (df[(df['Discount'] > 0) & (df['Discount'] <= 0.05)]['Profit'].sum())/(df[(df['Discount'] > 0) & (df['Discount'] <= 0.05)]['Sales'].sum()),
                     sum(df[(df['Discount'] > 0) & (df['Discount'] <= 0.05)]['Profit'] < 0) / sum(((df['Discount'] > 0) & (df['Discount'] <= 0.05))),
                     abs(df[(df['Discount'] > 0) & (df['Discount'] <= 0.05)]['Profit'][df[(df['Discount'] > 0) & (df['Discount'] <= 0.05)]['Profit'] < 0].sum())
                                                   ]
    discount_summary.loc[len(discount_summary)] = ["6%-10%", sum(((df['Discount'] > 0.05) & (df['Discount'] <= 0.10))),
                                                   df[(df['Discount'] > 0.05) & (df['Discount'] <= 0.10)]['Sales'].sum(),
                                                   df[(df['Discount'] > 0.05) & (df['Discount'] <= 0.10)]['Profit'].sum(),
                    (df[(df['Discount'] > 0.05) & (df['Discount'] <= 0.10)]['Profit'].sum())/(df[(df['Discount'] > 0.05) & (df['Discount'] <= 0.10)]['Sales'].sum()),
                     sum(df[(df['Discount'] > 0.05) & (df['Discount'] <= 0.10)]['Profit'] < 0) / sum(((df['Discount'] > 0.05) & (df['Discount'] <= 0.10))),
                     abs(df[(df['Discount'] > 0.05) & (df['Discount'] <= 0.10)]['Profit'][df[(df['Discount'] > 0.05) & (df['Discount'] <= 0.10)]['Profit'] < 0].sum())
                                                   ]
    discount_summary.loc[len(discount_summary)] = ["más de 10%", sum(df['Discount'] > 0.10), df[df['Discount'] > 0.10]['Sales'].sum(),
                                                   df[df['Discount'] > 0.10]['Profit'].sum(),
                                                  (df[df['Discount'] > 0.10]['Profit'].sum())/(df[df['Discount'] > 0.10]['Sales'].sum()),
                                                   sum(df[df['Discount'] > 0.10]['Profit'] < 0) / sum(df['Discount'] > 0.10),
                                                   abs(df[df['Discount'] > 0.10]['Profit'][df[df['Discount'] > 0.10]['Profit'] < 0].sum())
                                                   ]
    
    discount_summary.to_csv(PUBLISHED_FILE2, index=False)

    #Tercer DF

    top5 = df[(df['Profit'] < 0) & (df.groupby(['Customer Segment', 'Product Category'])['Profit'].transform('size') >= 100)].groupby(['Customer Segment', 'Product Category'])['Profit'].sum().abs().nlargest(5).reset_index(name='lost_profit')
    datos = df.groupby(['Customer Segment', 'Product Category'], as_index=False).agg(
        lines=('Profit', 'count'),
        sales=('Sales', 'sum'),
        profit=('Profit', 'sum')
    )
    
    priority_segments = pd.merge(
        top5,
        datos,
        on=['Customer Segment', 'Product Category'],
        how='left'
    )
    
    priority_segments['profit_margin'] = priority_segments['profit'] / priority_segments['sales']
    priority_segments = priority_segments[['Customer Segment', 'Product Category', 'lines', 'sales', 'profit', 'profit_margin', 'lost_profit' ]]
    priority_segments.to_csv(PUBLISHED_FILE3, index=False)

    return profitability_summary, discount_summary, priority_segments

   

