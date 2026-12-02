# WorldAnalytics – Dashboard interactivo de población mundial

## Información académica

- **Estudiante:** Gaby Daniela Solano
- **Universidad:** Universidad Latina de Costa Rica
- **Carrera:** Ingeniería en Sistemas
- **Curso:** BIS08 – Estructuras de Datos
- **Fecha:** 2 de diciembre de 2026

## Descripción del proyecto

WorldAnalytics es un dashboard interactivo desarrollado con Python y Streamlit que permite analizar y comparar indicadores de población mundial mediante datos obtenidos directamente de una API pública.

## Objetivo

Implementar un sistema de extracción, transformación y presentación de datos que permita al usuario explorar información demográfica mediante filtros y visualizaciones interactivas, sin necesidad de modificar el código fuente.

## Fuente de datos

- **API:** Banco Mundial.
- **Indicador:** Population, total.
- **Código:** SP.POP.TOTL.
- **URL:** https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL
- **Método:** GET.
- **Formato:** JSON.
- **Periodo consultado:** 2020–2025.

## Resultados de la extracción inicial

- Registros originales: 1.596.
- Registros válidos: 1.302.
- Países y economías: 217.
- Regiones: 7.
- Valores nulos después de la limpieza: 0.
- Registros duplicados: 0.

## Tecnologías utilizadas

- Python.
- Requests.
- Pandas.
- Streamlit.
- Plotly.

## Instalación

Ejecutar desde la terminal:

`py -m pip install -r requirements.txt`

## Ejecución

Para comprobar la extracción de datos:

`py extract.py`

Para iniciar el dashboard:

`py -m streamlit run app.py`

Abrir en el navegador:

http://localhost:8501

## Funcionalidades

- Extracción de datos desde una API pública.
- Conversión de JSON a DataFrame.
- Limpieza y validación de datos.
- Filtros por año, región y país.
- Indicadores demográficos.
- Ranking de población.
- Mapa mundial interactivo.
- Gráfico de evolución histórica.
- Gráfico de distribución poblacional.
- Tabla de datos detallados.
- Descarga de información en CSV.
- Conclusiones dinámicas.
- Manejo de excepciones.
- Almacenamiento en caché durante 10 minutos.
- Actualización manual de los datos.

## Conclusión

El análisis inicial permitió identificar a India como el país con mayor población en 2025, seguido de China y Estados Unidos.

La implementación de Streamlit permite transformar datos obtenidos desde una API en una aplicación interactiva, facilitando la interpretación de la información y la comparación entre diferentes países, regiones y periodos.

Los datos se consultan en vivo desde la API, aunque corresponden a cifras demográficas anuales publicadas por el Banco Mundial.