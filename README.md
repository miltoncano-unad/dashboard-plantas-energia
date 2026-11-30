# Plantas de generación eléctrica en el mundo – Dashboard interactivo

Dashboard en Streamlit que presenta los resultados del análisis exploratorio (EDA) de la Tarea 3 del curso Programación para el análisis de datos, pensado para personas que no trabajan con estadística.

El análisis usa la Global Power Plant Database (versión 1.3.0) del World Resources Institute, que reúne 34.936 plantas de generación eléctrica en 167 países con su capacidad instalada, su fuente de energía principal, su ubicación y una estimación de la energía generada. Escogí este dataset porque permite ver de qué fuentes depende la electricidad del mundo y qué tan concentrada está en pocas centrales grandes.

El tablero no es un análisis nuevo: muestra los mismos datos y conclusiones de la Tarea 3, con filtros por país, fuente de energía y capacidad para que cada persona explore la parte que le interesa.

**Dashboard publicado:** https://plantas-energia-milton.streamlit.app

![Captura del dashboard](captura_dashboard.png)

## Hallazgos principales

- La mitad de las plantas tiene menos de 16,7 MW, pero el promedio es de 163,4 MW porque unas pocas centrales muy grandes lo suben.
- Las plantas de más de 1.000 MW son solo el 4,5 % del total y tienen el 53 % de la capacidad mundial.
- El carbón (34 %) y el gas (26 %) concentran la mayor parte de la capacidad, aunque las plantas solares son las más numerosas.
- Las plantas de carbón son en promedio más del doble de grandes que las de gas (844 frente a 373 MW); la prueba t de Welch confirma que la diferencia no es casual.
- La mitad de las plantas no tiene registrado su año de entrada en operación.

## Archivos

- `app.py`: código del dashboard.
- `plantas.csv`: datos usados (10 columnas de la base original).
- `requirements.txt`: librerías necesarias.

## Ejecución local

1. Instalar Python 3.10 o superior.
2. Clonar el repositorio: `git clone https://github.com/miltoncano-unad/dashboard-plantas-energia.git`
3. Entrar a la carpeta e instalar las librerías: `pip install -r requirements.txt`
4. Ejecutar: `streamlit run app.py`
5. Abrir en el navegador http://localhost:8501

## Fuente de los datos

Global Energy Observatory, Google, KTH Royal Institute of Technology, University of Groningen y World Resources Institute. (2021). *Global Power Plant Database* (v1.3.0). https://datasets.wri.org/dataset/globalpowerplantdatabase

## Autor

Milton Alexander Cano García  
Programación para el análisis de datos (203008069), grupo 43  
Universidad Nacional Abierta y a Distancia (UNAD)  
Diciembre de 2026
