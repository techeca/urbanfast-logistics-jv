# UrbanFast Logistics S. A.

## 1. Propósito del proyecto

Proyecto académico de Ciencia de Datos orientado a examinar el desempeño operacional de una empresa de distribución de última milla. El análisis busca apoyar a las áreas de Operaciones y de Gestión y Control mediante indicadores, visualizaciones y archivos de salida reproducibles.

**Objetivo general:** analizar el cumplimiento de plazos, los tiempos de entrega, la asignación de vehículos, las incidencias y los costos operativos para identificar oportunidades de mejora.

**Preguntas de investigación**

- ¿Qué centros presentan mayores porcentajes de registros con cumplimiento de plazos?
- ¿Cómo varían los tiempos de entrega entre zonas urbanas, suburbanas y rurales?
- ¿Qué relación descriptiva existe entre la carga de envíos por vehículo y el cumplimiento?
- ¿Qué diferencias presentan los centros en incidencias y costos operativos?
- ¿Cómo cambia el cumplimiento durante el período analizado?

La organización y documentación del análisis siguen los principios de trazabilidad y reproducibilidad descritos por IACC (2026b). La comunicación de resultados se orienta tanto a las necesidades de cada área como a una interpretación responsable de los datos (IACC, 2026a).

## 2. Fuente y alcance de los datos

- **Fuente:** [dataset oficial del caso UrbanFast Logistics](data/raw/dataset_set_C_logistica_ultima_milla.xlsx), proporcionado en la actividad académica.
- **Registros:** 200.
- **Variables originales:** 10.
- **Período:** del 1 de febrero al 19 de agosto de 2025.
- **Centros:** CD Centro, CD Norte y CD Sur.
- **Zonas:** Rural, Suburbana y Urbana.
- **Unidad de observación:** registro operacional identificado por fecha, centro de distribución y zona de reparto. No contiene detalle individual de cada envío.
- **SHA-256 de la fuente utilizada:** `a3478b8eae0e14496425be9e967c808865863b8880fd25c102cb70ac60869819`.

El archivo original se conserva sin cambios. El [diccionario de datos](docs/diccionario_datos.md) detalla las variables, las definiciones de los indicadores y los archivos de salida.

## 3. Organización del repositorio

| Ubicación | Descripción |
|---|---|
| [data/raw/](data/raw/) | Datos originales, sin modificaciones. |
| [main.py](main.py) | Ejecución automatizada del análisis, indicadores, visualización y exportación. |
| [notebooks/](notebooks/) | Notebook documentado que reutiliza las funciones del script principal. |
| [dashboards/](dashboards/) | Dashboard generado a partir de los datos. |
| [outputs/](outputs/) | Resultados diferenciados de Operaciones y Gestión y Control. |
| [docs/](docs/) | Diccionario de datos y guía del flujo reproducible. |
| [requirements.txt](requirements.txt) | Versiones de las dependencias directas. |
| [requirements-notebook.txt](requirements-notebook.txt) | Dependencias para el notebook. |
| [verificar_reproducibilidad.py](verificar_reproducibilidad.py) | Prueba de consistencia de salidas y actualización controlada. |
| README.md | Guía de entrada: propósito, ejecución, resultados y limitaciones. |

El archivo `requirements-lock.txt`, cuando se genere en el equipo de trabajo, registra las versiones resueltas de las dependencias directas y transitivas. El directorio `.venv/` se excluye del control de versiones.

## 4. Instalación y ejecución

### Requisitos

- Python 3.12.
- Git.
- Visual Studio Code con extensiones Python y Jupyter (para ejecutar el notebook).
- Acceso a los archivos del repositorio.

Desde PowerShell, en la carpeta raíz del proyecto, crear un entorno virtual si todavía no existe e instalar las dependencias:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-notebook.txt
```

| Librería | Versión directa | Uso |
|---|---|---|
| Pandas | 2.2.3 | Lectura, transformación y agrupación de datos. |
| NumPy | 2.3.5 | Cálculos y validaciones numéricas. |
| Matplotlib | 3.10.8 | Construcción del dashboard. |
| Seaborn | 0.13.2 | Visualización estadística. |
| OpenPyXL | 3.1.5 | Lectura de Excel. |
| IPykernel | 6.29.5 | Ejecución del notebook en Jupyter. |

Registrar las versiones instaladas y conservarlas en Git:

```powershell
.\.venv\Scripts\python.exe -m pip freeze |
    Set-Content -Encoding ascii requirements-lock.txt
```

Para reproducir el entorno en otro equipo Windows compatible, utilizar el archivo de versiones resueltas una vez que esté disponible.

### Ejecutar el análisis

```powershell
.\.venv\Scripts\python.exe main.py
```

También puede abrirse el [notebook de análisis](notebooks/analisis_exploratorio.ipynb), seleccionarse el intérprete de `.venv` y ejecutar todas las celdas.

### Verificar reproducibilidad

```powershell
.\.venv\Scripts\python.exe verificar_reproducibilidad.py
```

El script compara dos ejecuciones independientes mediante SHA-256, verifica que la fuente no se modifique y prueba una actualización sintética temporal. Véase la [guía del flujo reproducible](docs/flujo_reproducible.md).

## 5. Etapas metodológicas

1. **Definición del problema y objetivos:** identificar necesidades de las áreas y definir las preguntas de investigación.
2. **Recolección:** conservar el Excel oficial en `data/raw/`.
3. **Validación y preparación:** verificar columnas, tipos, valores faltantes, categorías y valores numéricos; identificar registros con volúmenes inconsistentes.
4. **Análisis exploratorio:** obtener indicadores descriptivos y comparaciones por centro, zona, período y estado de cumplimiento.
5. **Visualización:** construir un dashboard integrado de seis visualizaciones.
6. **Exportación:** generar archivos diferenciados para Operaciones y Gestión y Control.
7. **Verificación y control de versiones:** comprobar la reproducción de resultados, registrar cambios en Git y documentar decisiones.

## 6. Resultados del análisis oficial

### Indicadores generales

| Indicador | Resultado |
|---|---:|
| Registros analizados | 200 |
| Registros con estado Cumple | 100 |
| Cumplimiento de plazos | 50,00 % |
| Tiempo promedio por registro | 6,42 horas |
| Incidencias informadas | 2.350 |
| Registros con volumen consistente | 115 (57,5 %) |
| Registros con volumen inconsistente | 85 (42,5 %) |
| Tasa de entrega del subconjunto consistente | 63,13 % |
| Costo operativo diario promedio informado | 3.005.807,20 u. m. |

**Nota.** Cumplimiento de plazos corresponde al porcentaje de registros con estado «Cumple», no al porcentaje de paquetes entregados a tiempo. La tasa de entrega de 63,13 % corresponde a la razón entre la suma de entregados y la suma de programados únicamente en los 115 registros consistentes; no es una estimación representativa del conjunto completo. La moneda no está especificada en el dataset.

### Centros de distribución

| Centro | Registros | Cumplimiento | Tiempo medio (h) | Incidencias medias | Costo diario medio (u. m.) |
|---|---:|---:|---:|---:|---:|
| CD Centro | 70 | 47,14 % | 6,60 | 12,46 | 2.993.851,00 |
| CD Norte | 72 | 56,94 % | 6,18 | 12,19 | 3.110.642,21 |
| CD Sur | 58 | 44,83 % | 6,48 | 10,34 | 2.890.097,07 |

CD Norte presenta el mayor cumplimiento y el mayor costo medio informado. CD Sur presenta el menor cumplimiento, pese a presentar menores incidencias y costos medios. Se recomienda revisar en conjunto el nivel de servicio y los recursos asignados, sin atribuir causalidad a las diferencias.

### Zonas de reparto

| Zona | Registros | Cumplimiento | Tiempo medio (h) |
|---|---:|---:|---:|
| Rural | 65 | 44,62 % | 7,00 |
| Suburbana | 64 | 54,69 % | 6,65 |
| Urbana | 71 | 50,70 % | 5,66 |

Las zonas rurales reportan el mayor tiempo medio y el menor cumplimiento. Conviene revisar la planificación de rutas y la factibilidad de los plazos comprometidos considerando diferencias territoriales.

### Carga operativa por estado

| Promedio por registro | Cumple | No cumple |
|---|---:|---:|
| Envíos programados | 255,99 | 272,03 |
| Vehículos en ruta | 23,32 | 20,58 |
| Envíos programados por vehículo | 15,05 | 18,67 |

Los registros con estado «No cumple» presentan mayor carga media por vehículo. El gráfico de dispersión no evidencia una relación lineal clara con el tiempo de entrega. Los resultados son descriptivos y no prueban causalidad.

### Dashboard exploratorio

![Dashboard exploratorio de desempeño operacional](dashboards/dashboard_exploratorio.png)

*Nota.* Visualizaciones generadas mediante Matplotlib y Seaborn a partir del dataset oficial; la tasa de entrega utiliza únicamente los registros con volúmenes consistentes. Elaboración propia.

### Resultados por área

| Destinatario | Archivo | Uso |
|---|---|---|
| Operaciones | [operaciones.csv](outputs/operaciones.csv) | Planificación de rutas, evaluación del volumen, tiempos, incidencias y vehículos. |
| Gestión y Control | [gestion_control.csv](outputs/gestion_control.csv) | Comparación de costos operativos, cumplimiento y volumen entregado. |

Los dos CSV contienen los 200 registros, utilizan delimitador punto y coma, decimal coma y codificación UTF-8 con BOM. En ambos se incorpora `volumen_consistente` para transparentar los registros que requieren revisión.

## 7. Calidad, límites y uso responsable

La validación inicial no encontró valores nulos en las variables originales ni filas exactamente duplicadas. Se identificaron 85 registros donde los envíos entregados superan los programados. Bajo el supuesto de que ambos campos miden el mismo universo, se trata de una inconsistencia que requiere revisión con el área responsable. Los registros se mantienen, se marcan mediante `volumen_consistente` y se excluyen únicamente del cálculo de la tasa de entrega. No se imputaron ni modificaron valores originales.

El dataset no especifica la moneda, no identifica envíos individuales ni permite confirmar el plazo contractual de cada paquete. Agosto cubre solamente hasta el día 19. Las comparaciones son descriptivas y no establecen causalidad. No deben emplearse para atribuir responsabilidades individuales ni justificar reasignaciones sin validación operacional complementaria.

## 8. Reproducibilidad y actualización

En la prueba realizada con Python 3.12.16 y las dependencias directas indicadas, los dos CSV y el PNG presentaron huellas SHA-256 iguales entre dos ejecuciones. El archivo original conservó su huella. Una prueba funcional con una fila sintética generó 201 registros en ambos CSV y un nuevo dashboard, sin modificar la fuente oficial. La fila de prueba no representa un evento real y no forma parte de los resultados oficiales.

Para incorporar una nueva fuente real, conservar la versión original, verificar el esquema y ejecutar, únicamente cuando exista el nuevo archivo:

```powershell
.\.venv\Scripts\python.exe main.py --dataset data/raw/logistica_actualizada.xlsx --output-dir runs/actualizacion_01
```

Revisar los indicadores y alertas y registrar la fuente y la versión del código utilizadas. La igualdad binaria del PNG se verifica en el mismo entorno gráfico; entre sistemas pueden aparecer diferencias de representación.

## 9. Trabajo colaborativo y mantenimiento

El proyecto utiliza Git para registrar las modificaciones. Se recomienda trabajar en ramas para nuevas funcionalidades o documentación, revisar los cambios antes de integrarlos a `main` y utilizar mensajes de commit descriptivos.

| Rol propuesto | Responsabilidad |
|---|---|
| Equipo de Ciencia de Datos | Mantener scripts, notebook, validaciones y documentación. |
| Operaciones | Validar definiciones, inconsistencias y hallazgos de entregas. |
| Gestión y Control | Revisar indicadores, costos y utilidad de los archivos de salida. |

Estos roles describen una propuesta de colaboración, no contribuciones individuales verificadas. Al compartir el repositorio, se deben conservar las fuentes autorizadas, evitar publicar datos sensibles y revisar los cambios que afecten las definiciones de los indicadores.

## 10. Conclusión

El análisis identifica oportunidades de revisión en las zonas rurales, la carga de trabajo por vehículo y el centro de distribución Sur. Su documentación y automatización permiten que otros equipos comprendan los resultados, reproduzcan los procedimientos y actualicen el análisis sin cambiar manualmente los cálculos. La principal mejora pendiente es validar la relación entre envíos programados y entregados antes de utilizar la tasa de entrega en decisiones gerenciales.

## Referencias

IACC. (2026a). *Aplicación práctica y reflexión ética*. Ciencia de Datos, semana 8.

IACC. (2026b). *Trabajo colaborativo en ciencias de datos*. Ciencia de Datos, semana 7.
