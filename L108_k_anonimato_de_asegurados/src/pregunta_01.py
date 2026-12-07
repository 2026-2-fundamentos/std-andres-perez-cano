from pathlib import Path
import pandas as pd
import json

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ACTIVITY_DIR / "data" / "insurance.csv.gz"
REPORT_FILE = ACTIVITY_DIR / "submission" / "privacy_report.json"
PUBLISHED_FILE = ACTIVITY_DIR / "submission" / "insurance_published.csv"

def pregunta_01():
    """
    Una aseguradora quiere publicar datos de sus afiliados para que un grupo
    de investigación estudie el costo de los seguros, sin que nadie pueda
    reconocer a una persona. El archivo `data/insurance.csv.gz` tiene una fila
    por afiliado con su edad (`age`), sexo (`sex`), índice de masa corporal
    (`bmi`), número de hijos (`children`), si fuma (`smoker`), región
    (`region`) y el costo de su seguro (`charges`).

    El archivo no tiene nombres ni documentos, pero eso no basta: la edad, el
    sexo, el índice de masa corporal, el número de hijos y la región son
    cuasi-identificadores, porque combinados pueden señalar a una persona.
    `smoker` es el atributo sensible que se quiere proteger.

    En este laboratorio usted va a medir el riesgo de reidentificación y a
    decidir qué publicar. Use estas definiciones:

    - Una clase de equivalencia es un grupo de registros con los mismos
      valores en todos los cuasi-identificadores. Un conjunto de datos cumple
      k-anonimato si toda clase tiene al menos k registros. Use k = 5.
    - `age_group`: `18-29`, `30-39`, `40-49` o `50-64`.
    - `bmi_group`: `bajo peso` (menos de 18.5), `normal` (desde 18.5 y menos
      de 25), `sobrepeso` (desde 25 y menos de 30) u `obesidad` (30 o más).
    - `children_group`: `0`, `1-2` o `3+`.

    Evalúe dos esquemas de generalización:

    - `with_children`: `age_group`, `sex`, `bmi_group`, `children_group` y
      `region`.
    - `without_children`: `age_group`, `sex`, `bmi_group` y `region`; el
      número de hijos no se publica.

    En cada esquema, suprima (no publique) los registros de las clases con
    menos de 5 registros. Luego, entre las clases publicadas, identifique las
    que no tienen diversidad en el atributo sensible, es decir, aquellas en
    las que todos los afiliados fuman o ninguno fuma: en esas clases, saber
    que alguien pertenece a ellas revela si fuma.

    Escriba `submission/privacy_report.json` con estas claves:

    - `original_k`: el menor tamaño de clase usando los cuasi-identificadores
      originales, sin generalizar.
    - `original_unique_records`: cuántos registros son los únicos de su clase
      con los cuasi-identificadores originales.
    - `schemes`: un diccionario con una entrada por esquema (`with_children` y
      `without_children`), cada una con las claves `quasi_identifiers` (la
      lista de columnas del esquema), `equivalence_classes` (clases antes de
      suprimir), `k_before_suppression`, `suppressed_records`,
      `published_records`, `published_classes`,
      `classes_without_smoker_diversity` y
      `records_without_smoker_diversity`.
    - `selected_scheme`: el esquema que suprime menos registros.
    - `mean_charges_original` y `mean_charges_published`: el costo promedio
      de todos los afiliados y el de los registros publicados con el esquema
      seleccionado.
    - `smoker_rate_original` y `smoker_rate_published`: la proporción de
      fumadores en ambos casos.

    Escriba también `submission/insurance_published.csv`, sin el índice de
    Pandas, con los registros publicados del esquema seleccionado, en el
    mismo orden del archivo original, y las columnas del esquema seguidas de
    `smoker` y `charges`.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "original_k": 1,
          "original_unique_records": 1330,
          "schemes": {
            "with_children": {
              "quasi_identifiers": ["age_group", "sex", ...],
              "equivalence_classes": 278,
              ...
            },
            ...
          },
          ...
        }
    """
    #Ajuste datos
    insurance = pd.read_csv(DATA_DIR)
    insurance = insurance[["age", "sex", "bmi", "children", "region", "smoker", "charges"]]
    insurance["age"] = pd.cut(
        insurance["age"],
        bins=[18, 30, 40, 50, 65],
        labels=["18-29", "30-39", "40-49", "50-64"],
        right=False,
    ).astype(str)
    
    insurance["bmi"] = pd.cut(
        insurance["bmi"],
        bins=[0, 18.5, 25, 30, 100],
        labels=["bajo peso", "normal", "sobrepeso", "obesidad"],
        right=False,
    ).astype(str)
    
    insurance["children"] = pd.cut(
        insurance["children"],
        bins=[0, 1, 3, 20],
        labels=["0", "1-2", "3+"],
        right=False,
    ).astype(str)
    
    insurance = insurance.rename(columns={"age": "age_group", "bmi": "bmi_group", "children": "children_group"})
    
    #Original
    orig_qi = ['age', 'sex', 'bmi', 'children', 'region']
    df = pd.read_csv(DATA_DIR)
    
    tamanos_originales = df.groupby(orig_qi).size()
    
    original_k = int(tamanos_originales.min())
    original_unique_records = int((tamanos_originales == 1).sum())

    mean_charges_original = df["charges"].mean()

    smoker_original = df["smoker"].value_counts()
    smoker_rate_original = smoker_original["yes"] / df.shape[0]
    
    #Children_with
    cols_with = ["age_group", "sex", "bmi_group", "children_group", "region"]

    tamanos_with = insurance.groupby(cols_with).size()
    
    equivalence_classes_with = int(len(tamanos_with))       
    k_before_suppression_with = int(tamanos_with.min())

    tamano_por_fila_with = insurance.groupby(cols_with)["smoker"].transform("size")

    publicados_with = insurance[tamano_por_fila_with >= 5].copy()
    
    suppressed_records_with = int((tamano_por_fila_with < 5).sum())
    published_records_with = int(len(publicados_with))
    published_classes_with = int(publicados_with.groupby(cols_with).ngroups)

    valores_unicos_smoker_with = publicados_with.groupby(cols_with)["smoker"].transform("nunique")

    sin_diversidad_with = valores_unicos_smoker_with == 1
    
    records_without_smoker_diversity_with = int(sin_diversidad_with.sum())
    classes_without_smoker_diversity_with = int(publicados_with[sin_diversidad_with].groupby(cols_with).ngroups)
    
    #Children_without
    cols_without = ["age_group", "sex", "bmi_group", "region"]
    
    tamanos_without = insurance.groupby(cols_without).size()
    
    equivalence_classes_without = int(len(tamanos_without))       
    k_before_suppression_without = int(tamanos_without.min())
    
    tamano_por_fila_without = insurance.groupby(cols_without)["smoker"].transform("size")

    publicados_without = insurance[tamano_por_fila_without >= 5].copy()
    publicados_without = publicados_without.drop(columns=["children_group"])
    
    suppressed_records_without = int((tamano_por_fila_without < 5).sum())
    published_records_without = int(len(publicados_without))
    published_classes_without = int(publicados_without.groupby(cols_without).ngroups)

    valores_unicos_smoker_without = publicados_without.groupby(cols_without)["smoker"].transform("nunique")

    sin_diversidad_without = valores_unicos_smoker_without == 1
    
    records_without_smoker_diversity_without = int(sin_diversidad_without.sum())
    classes_without_smoker_diversity_without = int(publicados_without[sin_diversidad_without].groupby(cols_without).ngroups)
    
    mean_charges_published = publicados_without["charges"].mean()

    smoker_published = publicados_without["smoker"].value_counts()
    smoker_rate_published = smoker_published["yes"] / publicados_without.shape[0]

    publicados_without.to_csv(PUBLISHED_FILE, index=False)

    #Reporte
    cosas = {
        "original_k": original_k,
        "original_unique_records": original_unique_records,
        "schemes": { 
          "with_children": {
            "quasi_identifiers": cols_with,
            "equivalence_classes": equivalence_classes_with, 
            "k_before_suppression": k_before_suppression_with,
            "suppressed_records": suppressed_records_with,
            "published_records": published_records_with,
            "published_classes": published_classes_with,
            "classes_without_smoker_diversity": classes_without_smoker_diversity_with,
            "records_without_smoker_diversity": records_without_smoker_diversity_with 
            },
          "without_children": {
            "quasi_identifiers": cols_without,
            "equivalence_classes": equivalence_classes_without,  
            "k_before_suppression": k_before_suppression_without,  
            "suppressed_records": suppressed_records_without,
            "published_records": published_records_without,
            "published_classes": published_classes_without,
            "classes_without_smoker_diversity": classes_without_smoker_diversity_without,
            "records_without_smoker_diversity": records_without_smoker_diversity_without
            }
        },
        "selected_scheme": "without_children",
        "mean_charges_original": mean_charges_original,
        "mean_charges_published": mean_charges_published,
        "smoker_rate_original": smoker_rate_original,
        "smoker_rate_published": smoker_rate_published
    }
    with open(REPORT_FILE, "w", encoding="utf-8") as archivo:
          json.dump(cosas, archivo, indent=4, ensure_ascii=False)
    
    
    return cosas
