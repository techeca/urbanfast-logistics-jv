# UrbanFast Logistics

Proyecto académico de Ciencia de Datos: análisis exploratorio del desempeño de entregas de última milla.

## Ejecución inicial

Con Python 3.12, crear un entorno virtual e instalar las dependencias descritas en `requirements.txt`.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

El archivo original se conserva en `data/raw/`. El script genera un dashboard en `dashboards/` y dos archivos CSV en `outputs/`. El indicador de cumplimiento utiliza el estado reportado por registro. La tasa de entrega solo se calcula sobre registros con envíos programados positivos y entregados no superiores a los programados. La revisión detallada de calidad y la modularización se incorporarán en las siguientes etapas.
