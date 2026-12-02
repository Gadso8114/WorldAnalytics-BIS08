
import requests
import pandas as pd

BASE_URL = "https://api.worldbank.org/v2"


def consultar_api(url, parametros):

    respuesta = requests.get(
        url,
        params=parametros,
        timeout=30
    )

    respuesta.raise_for_status()

    datos = respuesta.json()

    if (
        not isinstance(datos, list)
        or len(datos) < 2
        or not isinstance(datos[1], list)
    ):
        raise ValueError(
            "La API devolvio un formato inesperado."
        )

    if int(datos[0].get("pages", 1)) > 1:
        raise ValueError(
            "La respuesta requiere paginacion adicional."
        )

    return datos[1]


def obtener_datos():

    # EXTRACT: consultar poblacion

    poblacion = consultar_api(
        f"{BASE_URL}/country/all/indicator/SP.POP.TOTL",
        {
            "format": "json",
            "date": "2020:2025",
            "per_page": 20000
        }
    )

    # Consultar informacion de paises

    paises = consultar_api(
        f"{BASE_URL}/country",
        {
            "format": "json",
            "per_page": 400
        }
    )

    # Excluir agrupaciones regionales

    paises_validos = {
        pais["id"]: {
            "Pais": pais["name"],
            "Region": pais["region"]["value"]
        }
        for pais in paises
        if pais["region"]["value"] != "Aggregates"
    }

    # TRANSFORM: organizar registros

    registros = []

    for dato in poblacion:

        codigo = dato["countryiso3code"]

        if codigo not in paises_validos:
            continue

        if dato["value"] is None:
            continue

        registros.append({
            "Codigo": codigo,
            "Pais": paises_validos[codigo]["Pais"],
            "Region": paises_validos[codigo]["Region"],
            "Anio": dato["date"],
            "Poblacion": dato["value"]
        })

    df = pd.DataFrame(registros)

    if df.empty:
        raise ValueError("No se encontraron datos.")

    # Limpieza y validacion

    df["Anio"] = pd.to_numeric(
        df["Anio"],
        errors="coerce"
    )

    df["Poblacion"] = pd.to_numeric(
        df["Poblacion"],
        errors="coerce"
    )

    df = df.dropna()

    df = df.drop_duplicates(
        subset=["Codigo", "Anio"]
    )

    df = df[df["Poblacion"] > 0]

    if df.empty:
        raise ValueError(
            "No quedaron registros validos."
        )

    df["Anio"] = df["Anio"].astype(int)
    df["Poblacion"] = df["Poblacion"].astype(int)

    # Traducir regiones

    regiones = {
    "Latin America & Caribbean":
        "América Latina y el Caribe",

    "North America":
        "América del Norte",

    "Europe & Central Asia":
        "Europa y Asia Central",

    "East Asia & Pacific":
        "Asia Oriental y Pacífico",

    "South Asia":
        "Asia Meridional",

    "Sub-Saharan Africa":
        "África Subsahariana",

    "Middle East & North Africa":
        "Oriente Medio y África del Norte",

    "Middle East, North Africa, Afghanistan & Pakistan":
        "Oriente Medio, África del Norte, Afganistán y Pakistán"
}

    df["Region"] = df["Region"].replace(regiones)

    return df.sort_values(
        ["Anio", "Poblacion"],
        ascending=[False, False]
    ).reset_index(drop=True)


if __name__ == "__main__":

    try:

        print("Consultando API del Banco Mundial...")

        df = obtener_datos()

        print("\n=== DATOS EXTRAIDOS ===")
        print(df.head(15).to_string(index=False))

        print("\n=== VALIDACION DE DATOS ===")

        print("Cantidad de filas:", len(df))

        print("Cantidad de columnas:", len(df.columns))

        print("Paises y economias:", df["Codigo"].nunique())

        print("Regiones:", df["Region"].nunique())

        print("Columnas:", df.columns.tolist())

        print("\nAnios disponibles:")
        print(sorted(df["Anio"].unique().tolist()))

        print("\nValores nulos:")
        print(df.isnull().sum())

        print("\nRegistros duplicados:")
        print(
            df.duplicated(
                subset=["Codigo", "Anio"]
            ).sum()
        )

        print("\nPoblaciones negativas o iguales a cero:")
        print((df["Poblacion"] <= 0).sum())

        print("\n=== ESTADISTICAS ===")
        print(df["Poblacion"].describe())

        print("\nEXTRACCION COMPLETADA CORRECTAMENTE")

    except requests.exceptions.Timeout:

        print("Error: la API tardo demasiado.")

    except requests.exceptions.ConnectionError:

        print("Error: no hay conexion con la API.")

    except requests.exceptions.RequestException as error:

        print("Error HTTP:", error)

    except (ValueError, KeyError, TypeError, IndexError) as error:

        print("Error en los datos:", error)
