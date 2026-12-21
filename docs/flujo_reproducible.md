# Flujo de trabajo reproducible

## Capas del proyecto

- `data/raw/`: archivos fuente sin cambios. Se conserva la versión oficial.
- `main.py`: orquestador del pipeline.
- `src/`: módulos externos para carga, análisis, visualización y persistencia.
- `tests/`: pruebas de componentes.
- `notebooks/analisis_exploratorio.ipynb`: ejecución documentada paso a paso. Importa las funciones de `src/` y evita duplicar cálculos.
- `requirements.txt` y `requirements-notebook.txt`: dependencias y versiones directas.
- `outputs/` y `dashboards/`: entregables regenerables de la versión oficial.
- `runs/`: salidas locales de otras versiones de datos, excluidas del control de versiones por defecto.
- `verificar_reproducibilidad.py`: prueba independiente de reproducibilidad y actualización.

## Preparar el entorno en macOS

Si ya existe un entorno virtual, activarlo y actualizar las dependencias:

```bash
source .venv/bin/activate
python -m pip install -r requirements-notebook.txt
python -m pip freeze > requirements-lock.txt
python main.py
python consultar_resultados.py
python -m unittest discover -s tests -v
python verificar_reproducibilidad.py
```

Si no existe, crear primero el entorno con Python 3.12. Registrar en Git las versiones resueltas. El notebook debe seleccionar el intérprete del entorno virtual.

## Preparar el entorno en Windows

Instalar Python 3.12 y abrir el directorio raíz en Visual Studio Code. Para un entorno nuevo:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-notebook.txt
.\.venv\Scripts\python.exe -m pip freeze | Set-Content -Encoding ascii requirements-lock.txt
```

Registrar en Git el archivo de versiones resueltas (`requirements-lock.txt`). Para replicar el entorno en otro equipo Windows con la misma versión de Python, instalar desde ese archivo en un entorno virtual nuevo. El notebook se ejecuta con la extensión Jupyter de VS Code y el intérprete `.venv`.

## Ejecutar el análisis oficial

```powershell
.\.venv\Scripts\python.exe main.py
.\.venv\Scripts\python.exe verificar_reproducibilidad.py
```

La prueba ejecuta el pipeline dos veces en carpetas temporales independientes, compara las huellas SHA-256 de los dos CSV por área, el dashboard, los dos CSV estadísticos y el artefacto Joblib, los cuatro CSV de auditoría y el dashboard de calidad (11 archivos), y comprueba que la fuente y los archivos Python de la canalización no se hayan alterado. Después realiza una prueba sintética con una fila adicional; no representa una nueva operación real y no altera ni se incorpora a los resultados oficiales. Las carpetas temporales desaparecen al terminar la prueba. La igualdad binaria del PNG se exige dentro del mismo entorno; entre sistemas operativos, fuentes y configuraciones gráficas pueden cambiar su hash aunque los datos sean iguales.

## Actualizar con datos reales

1. Conservar el dataset oficial y guardar la fuente nueva bajo un nombre distinto en `data/raw/`.
2. Confirmar que sus columnas, tipos y unidades corresponden al mismo esquema.
3. Ejecutar el análisis especificando la nueva fuente y un directorio de resultados independiente. Ejemplo (solo cuando exista el archivo):

```powershell
.\.venv\Scripts\python.exe main.py --dataset data/raw/logistica_actualizada.xlsx --output-dir runs/actualizacion_01
```

4. Revisar los CSV de auditoría generados antes de preparar los datos. Si los controles basales bloquean el análisis, conciliar la fuente antes de reintentar en un directorio de resultados independiente. Comparar los resultados con la versión oficial si pasa los controles.
5. Registrar la fuente y los cambios autorizados en Git, identificando el commit correspondiente. Compartir los datos únicamente con quienes tengan autorización. Los artefactos alternativos están en `runs/` y pueden incorporarse de manera selectiva cuando corresponda.

## Gestión de versiones

Utilizar commits descriptivos para cambios verificables, ramas de trabajo para nuevas funciones y revisión antes de integrar cambios. Documentar cambios de esquema, dependencias y resultados, y conservar las fuentes originales. La arquitectura modular se documenta en [arquitectura_modular.md](arquitectura_modular.md).
