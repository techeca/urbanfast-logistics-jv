# Arquitectura modular

El script principal coordina funciones con una responsabilidad definida. El notebook usa las mismas funciones y parámetros, sin duplicar las fórmulas analíticas.

| Módulo | Responsabilidad |
|---|---|
| `src/configuracion.py` | Rutas y esquema de datos. |
| `src/calidad.py` | Auditoría previa de la fuente, exportación de banderas y dashboard de calidad. |
| `src/datos.py` | Lectura y validación inicial del Excel, generación de variables derivadas. |
| `src/analitica.py` | KPI, comparaciones, estadística descriptiva con NumPy, Spearman con SciPy y procesamiento independiente de centros con Joblib. |
| `src/visualizacion.py` | Generación del dashboard original. |
| `src/salidas.py` | Exportación de CSV y persistencia/carga de resultados Joblib. |
| `main.py` | Coordinación de los módulos y argumentos de ejecución. |
| `consultar_resultados.py` | Consulta de los resultados previamente guardados sin leer ni procesar el Excel. |
| `tests/test_calidad.py` | Verificación de alertas y controles basales con fuente oficial y casos sintéticos temporales. |
| `tests/test_modulos.py` | Pruebas de cálculo, equivalencia serie/paralelo y recuperación de resultados. |

## Uso desde macOS

Desde la raíz, con el entorno virtual existente:

```bash
source .venv/bin/activate
python -m pip install -r requirements-notebook.txt
python -m pip freeze > requirements-lock.txt
python main.py
python consultar_resultados.py
python -m unittest discover -s tests -v
python verificar_reproducibilidad.py
```

En Windows PowerShell, reemplazar `python` por `.\.venv\Scripts\python.exe` y generar el lock con `Set-Content -Encoding ascii`.

`main.py` conserva los argumentos `--dataset` y `--output-dir`, e incorpora `--n-jobs` para definir las tareas simultáneas (por defecto, 2). El procesamiento por centro es independiente. Para un dataset de 200 registros no se afirma una mejora de rendimiento: el beneficio demostrado es la reutilización y la equivalencia de las salidas seriales y paralelas.

## Criterios de análisis

- NumPy calcula media, desviación estándar muestral y percentiles 25, 50 y 75 de tiempos finitos.
- SciPy calcula rho de Spearman y el valor p exploratorio para carga por vehículo respecto de tiempo y cumplimiento (1/0), e incidencias respecto de tiempo. Se excluyen solo pares no finitos; casos constantes o insuficientes generan valores faltantes. La independencia de las observaciones no se ha validado, por lo que los valores p se interpretan con cautela.
- Joblib distribuye el cálculo por centro y guarda un diccionario con los KPI, las estadísticas y la huella del dataset. Se regeneran los artefactos al ejecutar la canalización con una fuente nueva; no se reutiliza un artefacto de una versión anterior para representar datos actualizados.
- No cargar archivos Joblib de fuentes no confiables, ya que deserializar estos objetos puede ejecutar código.
- Las definiciones y salidas de las primeras tres preguntas se mantienen. Los 85 registros con volumen inconsistente permanecen visibles y se excluyen únicamente de la tasa de entrega, según las reglas originales.

## Referencia

IACC. (2026b). *Trabajo colaborativo en ciencias de datos*. Ciencia de Datos, semana 7.
