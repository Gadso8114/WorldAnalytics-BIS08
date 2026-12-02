import requests

url = "https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL"

try:
    respuesta = requests.get(
        url,
        params={
            "format": "json",
            "date": "2020:2025",
            "per_page": 20000
        },
        timeout=30
    )

    respuesta.raise_for_status()
    datos = respuesta.json()

    print("Codigo HTTP:", respuesta.status_code)
    print("Conexion exitosa")
    print("Cantidad de registros:", len(datos[1]))
    print("Primeros registros:", datos[1][:3])

except Exception as error:
    print("Error:", error)