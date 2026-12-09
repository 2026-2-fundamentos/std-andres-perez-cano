import pandas as pd
from pathlib import Path

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ACTIVITY_DIR / "data" / "flights_by_carrier_day_hour.csv.gz"
PUBLISHED_FILE1 = ACTIVITY_DIR / "submission" / "hourly_delay_rates.csv"
PUBLISHED_FILE2 = ACTIVITY_DIR / "submission" / "carrier_adjusted_delays.csv"

def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Una autoridad aeronáutica publica cada año un ranking de aerolíneas según
    su tasa de demora, y algunas aerolíneas se quejan de que es injusto: las
    demoras se acumulan a lo largo del día, de modo que una aerolínea con
    muchos vuelos en la tarde y la noche parece peor aunque opere igual de
    bien que las demás. Su tarea es construir un ranking que tenga en cuenta
    la mezcla de horarios de cada aerolínea.

    El archivo `data/flights_by_carrier_day_hour.csv.gz` tiene los vuelos
    nacionales entre 2006 y 2008, agregados por año, mes, día de la semana,
    hora programada de salida (`scheduled_departure_hour`) y aerolínea
    (`reporting_airline`). Use las columnas `operated_flights` (vuelos
    operados) y `delayed_departure_15_flights` (vuelos que salieron con 15
    minutos o más de demora).

    Siga estos pasos:

    1. Calcule la tasa nacional de demora de cada hora programada de salida:
       vuelos demorados sobre vuelos operados, con todas las aerolíneas
       juntas.
    2. Para cada aerolínea, calcule las demoras esperadas: en cada hora,
       multiplique sus vuelos operados por la tasa nacional de esa hora, y
       sume sobre todas las horas. Son las demoras que tendría si en cada hora
       se comportara como el promedio nacional.
    3. Divida las demoras observadas entre las esperadas. Un valor mayor que 1
       significa que la aerolínea se demora más de lo que explican sus
       horarios.

    Genere dos archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `hourly_delay_rates.csv`, con una fila por hora, de 0 a 23:
       `scheduled_departure_hour`, `operated_flights`,
       `delayed_departure_15_flights` y `delay_rate`.

    2. `carrier_adjusted_delays.csv`, con una fila por aerolínea:
       `reporting_airline`, `operated_flights`,
       `delayed_departure_15_flights`, `delay_rate` (la tasa sin ajustar),
       `expected_delayed_flights`, `observed_to_expected_ratio`, `crude_rank`
       y `adjusted_rank`. Incluya solamente aerolíneas con al menos 100 000
       vuelos operados. `crude_rank` es la posición según `delay_rate` y
       `adjusted_rank` la posición según `observed_to_expected_ratio`; en
       ambos, 1 es la peor aerolínea. Ordene la tabla por `adjusted_rank`.

    Compare los dos rankings: las aerolíneas que cambian de posición son las
    que el ranking sin ajustar juzga mal por sus horarios.

    La función también debe retornar las dos tablas, en el mismo orden.

    Ejemplo del formato de `carrier_adjusted_delays.csv`:

        reporting_airline,operated_flights,...,crude_rank,adjusted_rank
        EV,819223,...,1,1
        ...
    """
    #Original
    flights_by_carrier_day_hour = pd.read_csv(DATA_DIR)

    #Primero
    hourly_delay_rates = (
        flights_by_carrier_day_hour
        .groupby("scheduled_departure_hour", as_index=False)
        .agg(
            operated_flights=("operated_flights", "sum"),
            delayed_departure_15_flights=("delayed_departure_15_flights", "sum") 
        )
        .assign(
            delay_rate = lambda x: x["delayed_departure_15_flights"] / x["operated_flights"]
        )
    )
    
    hourly_delay_rates.to_csv(PUBLISHED_FILE1, index=False)

    #Segundo

    
    expected_by_carrier = (
        flights_by_carrier_day_hour
        .groupby(["reporting_airline", "scheduled_departure_hour"], as_index=False)["operated_flights"]
        .sum()
        .merge(
            hourly_delay_rates[["scheduled_departure_hour", "delay_rate"]],
            on="scheduled_departure_hour",
            how="left"
        )
        .assign(
            expected_delayed_flights = lambda x: x["operated_flights"] * x["delay_rate"]
        )
        .groupby("reporting_airline", as_index=False)["expected_delayed_flights"]
        .sum()
    )
    carrier_adjusted_delays = (
        flights_by_carrier_day_hour
        .groupby("reporting_airline", as_index=False)
        .agg(
            operated_flights=("operated_flights", "sum"),
            delayed_departure_15_flights=("delayed_departure_15_flights", "sum")
        )
        .query("operated_flights >= 100000")
        .merge(expected_by_carrier, on="reporting_airline", how="left")
        .assign(
            delay_rate = lambda x: x["delayed_departure_15_flights"] / x["operated_flights"],
            expected_delayed_flights = lambda x: x["expected_delayed_flights"],
            observed_to_expected_ratio = lambda x: x["delayed_departure_15_flights"] / x["expected_delayed_flights"]
        )[
          
            [
                "reporting_airline",
                "operated_flights",
                "delayed_departure_15_flights",
                "delay_rate",
                "expected_delayed_flights",
                "observed_to_expected_ratio"
            ]
        ]
    )
    carrier_adjusted_delays = (
        carrier_adjusted_delays
        .sort_values("delay_rate", ascending=False)
        .assign(
            crude_rank = lambda x: range(1, len(x) + 1)
        )
        .sort_values("observed_to_expected_ratio", ascending=False)
        .assign(
            adjusted_rank = lambda x: range(1, len(x) + 1) # Cambia 'adjusted_rank' por el nombre que necesites
        )
        .reset_index(drop=True)
    )
    carrier_adjusted_delays.to_csv(PUBLISHED_FILE2, index=False)

    return hourly_delay_rates, carrier_adjusted_delays
