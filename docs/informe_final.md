# Informe final del proyecto de ciencia de datos

## UrbanFast Logistics S. A. — Logística de última milla

### 1. Introducción

UrbanFast Logistics S. A. requiere comprender las variaciones en tiempos de entrega, cumplimiento, incidencias, recursos y costos para respaldar decisiones operacionales. Este proyecto realiza un análisis exploratorio de datos agregados, con énfasis en la reproducibilidad, la comunicación de resultados y el uso responsable de la información.

### 2. Objetivos y preguntas de investigación

**Objetivo general:** examinar el desempeño de las entregas de última milla y generar información reproducible para apoyar la gestión operacional y el control de costos.

Objetivos específicos:

- Comparar el cumplimiento y el tiempo medio por centro y zona.
- Examinar la distribución temporal del cumplimiento y la relación descriptiva entre recursos, volumen, incidencias y tiempos.
- Evaluar la calidad de la fuente y las limitaciones de sus indicadores.
- Entregar resultados reutilizables a Operaciones y Gestión y Control.

| Pregunta de investigación | Evidencia |
|---|---|
| ¿Qué centros presentan mayor cumplimiento? | Comparación por centro y dashboard. |
| ¿Cómo varían tiempos y cumplimiento según la zona? | Comparación territorial y dashboard. |
| ¿Qué asociación existe entre carga por vehículo y cumplimiento? | Comparación por estado y correlación de Spearman. |
| ¿Cómo difieren los centros en costos e incidencias? | Indicadores agrupados y salidas por área. |
| ¿Cómo cambia el cumplimiento a través del tiempo? | Serie mensual del dashboard. |

### 3. Fuente y metodología

Se utiliza el [dataset oficial del caso](../data/raw/dataset_set_C_logistica_ultima_milla.xlsx), con 200 registros y 10 variables originales, entre el 1 de febrero y el 19 de agosto de 2025. La unidad de observación es el registro operacional (fecha, centro y zona), no un envío individual. La fuente se conserva sin cambios; SHA-256:

`a3478b8eae0e14496425be9e967c808865863b8880fd25c102cb70ac60869819`

El proceso se organiza en definición del problema, lectura de la fuente, auditoría de calidad, preparación de datos, cálculo y visualización de indicadores, exportación de resultados, evaluación y documentación. El flujo integra Pandas, NumPy, SciPy, Joblib, Matplotlib, Seaborn y OpenPyXL en funciones externas utilizadas tanto por el script como por el notebook. El diseño modular permite reproducir las etapas y actualizar la fuente sin modificar innecesariamente el código (IACC, 2026b).

Véanse el [diccionario de datos](diccionario_datos.md), el [flujo reproducible](flujo_reproducible.md), la [arquitectura modular](arquitectura_modular.md) y el [notebook](../notebooks/analisis_exploratorio.ipynb).

### 4. Resultados operacionales

| Indicador | Resultado |
|---|---:|
| Registros analizados | 200 |
| Registros con estado Cumple | 100 (50,00 %) |
| Tiempo medio por registro | 6,42 h |
| Incidencias informadas | 2.350 |
| Costo operativo diario medio informado | 3.005.807,20 u. m. |

*Nota.* El cumplimiento corresponde a registros con estado «Cumple», no al porcentaje de paquetes puntuales. La fuente no especifica moneda. Los tiempos se promedian por registro.

**Figura 1**

*Dashboard exploratorio de desempeño logístico*

![Dashboard exploratorio](../dashboards/dashboard_exploratorio.png)

*Nota.* Dashboard generado mediante Python a partir de la fuente oficial. Elaboración propia.

#### Centros y zonas

| Centro | Registros | Cumplimiento | Tiempo medio (h) | Incidencias medias | Costo diario medio (u. m.) |
|---|---:|---:|---:|---:|---:|
| CD Centro | 70 | 47,14 % | 6,60 | 12,46 | 2.993.851,00 |
| CD Norte | 72 | 56,94 % | 6,18 | 12,19 | 3.110.642,21 |
| CD Sur | 58 | 44,83 % | 6,48 | 10,34 | 2.890.097,07 |

CD Norte posee la mayor proporción de registros con cumplimiento y el mayor costo medio informado. CD Sur presenta menor cumplimiento y la mayor dispersión de tiempos (desviación estándar muestral de 3,321 h); las diferencias no demuestran que el costo o las incidencias sean sus causas.

| Zona | Registros | Cumplimiento | Tiempo medio (h) |
|---|---:|---:|---:|
| Rural | 65 | 44,62 % | 7,00 |
| Suburbana | 64 | 54,69 % | 6,65 |
| Urbana | 71 | 50,70 % | 5,66 |

La zona rural tiene el mayor tiempo medio y el menor cumplimiento. Conviene estudiar restricciones de distancia, accesibilidad y capacidad, variables que no se encuentran disponibles en la fuente.

#### Recursos y comportamiento temporal

Los registros con estado «No cumple» presentan una carga media de 18,67 envíos programados por vehículo, comparada con 15,05 en registros «Cumple». Las correlaciones de Spearman entre carga por vehículo y tiempo (-0,0266), carga por vehículo y cumplimiento (-0,1356) e incidencias y tiempo (0,0249) son débiles. No puede atribuirse causalidad a los recursos asignados; la independencia de las observaciones y los efectos de otras variables no se han validado.

| Mes de 2025 | Registros | Cumple | % de registros Cumple |
|---|---:|---:|---:|
| Febrero | 28 | 12 | 42,86 % |
| Marzo | 31 | 16 | 51,61 % |
| Abril | 30 | 18 | 60,00 % |
| Mayo | 31 | 15 | 48,39 % |
| Junio | 30 | 16 | 53,33 % |
| Julio | 31 | 14 | 45,16 % |
| Agosto (hasta el 19) | 19 | 9 | 47,37 % |

Abril registra el mayor cumplimiento mensual, mientras que febrero registra el menor. La secuencia no muestra una mejora sostenida y agosto es parcial; no se debe interpretar como un mes completo.

### 5. Evaluación de calidad y limitaciones

La auditoría examina el archivo original antes de la preparación. No se identificaron valores faltantes, filas duplicadas, fechas o categorías inválidas, valores negativos ni atípicos por el criterio univariado IQR. La completitud es 100 %. Sin embargo, 85 de los 200 registros (42,5 %) muestran un volumen entregado superior al programado.

**Figura 2**

*Dashboard de calidad de los datos operacionales*

![Dashboard de calidad](../dashboards/dashboard_calidad.png)

*Nota.* Las alertas representan condiciones que requieren revisión de la definición operacional, no errores de captura confirmados. Elaboración propia.

La razón bruta de entregados/programados es 96,34 %, mientras que la razón calculada en los 115 registros de volumen comparable es 63,13 %. La diferencia de 33,21 puntos porcentuales evidencia sensibilidad a la regla. Ninguna cifra debe interpretarse como tasa global de entrega validada: podría haber arrastre de envíos pendientes y sesgo de selección. El CD Sur tiene 30 alertas en 58 registros (51,72 %) y la zona suburbana 32 en 64 (50 %).

Se preservaron los 200 registros, se marcaron las alertas y se excluyeron los casos no comparables únicamente del cálculo de la tasa de entrega. No se imputaron ni corrigieron los valores originales. Una validación basal fallida impide generar un nuevo análisis y conserva los CSV de diagnóstico. El archivo no posee identificadores de envíos, fechas de compromiso y entrega individuales, distancias, capacidades ni moneda; tampoco asegura cobertura de todas las combinaciones por día.

Una comunicación responsable debe exponer incertidumbre, evitar conclusiones causales o atribuciones personales injustificadas y promover la conciliación de datos antes de decidir (IACC, 2026a). Consultar la [evaluación detallada de calidad](evaluacion_calidad.md).

### 6. Entregables y reproducibilidad

| Componente | Ubicación | Destinatario / utilidad |
|---|---|---|
| Notebook | [notebooks/analisis_exploratorio.ipynb](../notebooks/analisis_exploratorio.ipynb) | Reejecución e interpretación paso a paso |
| Fuente | [data/raw/](../data/raw/) | Trazabilidad |
| Scripts | [main.py](../main.py), [src/](../src/) | Automatización modular |
| Operaciones | [operaciones.csv](../outputs/operaciones.csv) | Fecha, centro, zona, envíos, tiempos, incidencias y vehículos |
| Gestión y Control | [gestion_control.csv](../outputs/gestion_control.csv) | Fecha, centro, costos, cumplimiento y volumen entregado |
| Resultados estadísticos | [estadísticas](../outputs/estadisticas_centros.csv), [correlaciones](../outputs/correlaciones.csv), [Joblib](../outputs/resultados_analiticos.joblib) | Análisis complementario y reutilización |
| Calidad | [resumen](../outputs/calidad_resumen.csv), [perfil](../outputs/calidad_variables.csv), [registros](../outputs/calidad_registros.csv), [grupos](../outputs/calidad_grupos.csv) | Auditoría y trazabilidad de alertas |
| Dashboards | [dashboards/](../dashboards/) | Exploración visual |
| Requisitos, pruebas y documentación | [requirements.txt](../requirements.txt), [tests/](../tests/), [README](../README.md) | Reproducción y mantenimiento |

Los dos CSV por área contienen 200 registros. En la verificación local de referencia se aprobaron ocho pruebas unitarias y se obtuvieron once archivos idénticos entre dos ejecuciones en el mismo entorno. Una prueba sintética de actualización produjo 201 filas en ambos CSV sin alterar la fuente original; no representa datos reales. Los PNG pueden diferir entre plataformas por fuentes/configuración gráfica.

Los pasos de reproducción y verificación se explican en [README](../README.md). El archivo de versiones resueltas se genera en el entorno real mediante `python -m pip freeze > requirements-lock.txt`.

### 7. Trabajo colaborativo y control de versiones

Git permite conservar el historial de cambios, y GitHub centraliza archivos, ramas, revisiones e incidencias. El flujo de publicación se explica en [publicacion_github.md](publicacion_github.md) y las reglas para contribuciones en [CONTRIBUTING.md](../CONTRIBUTING.md).

Se propone que Ciencia de Datos mantenga scripts y pruebas, Operaciones concilie las alertas y Gestión y Control revise la pertinencia de los costos e indicadores. Son responsabilidades propuestas, no aportes reales atribuidos a terceros. La colaboración verificable se documenta mediante commits, pull requests, revisiones e incidencias que efectivamente existan. Una revisión propia no equivale a aprobación de otra persona.

La versión compartida debe incluir este informe, la fuente autorizada, el notebook ejecutado por el responsable, los scripts, los resultados, las dependencias y las pruebas. Se recomienda mantener privado el repositorio si no se ha autorizado difundir los datos; facilitar acceso al evaluador y comprobar su recepción.

### 8. Conclusiones y recomendaciones

El análisis identifica oportunidades de revisión en el CD Sur, la distribución rural y la carga de trabajo por vehículo. Se recomienda investigar la factibilidad de rutas y plazos, revisar asignación de recursos y contrastar costos con niveles de servicio. Estas acciones son hipótesis de mejora que requieren validación operacional.

La principal limitación es el exceso de entregas respecto del volumen programado en 42,5 % de los registros. Es prioritario conciliar los datos con definiciones de negocio y, si es posible, registros individuales de envíos. No corresponde declarar una tasa global de entrega confiable hasta resolver la ambigüedad. El proceso modular, las pruebas, las salidas por área y el versionamiento permiten mantener un análisis transparente y actualizable.

### Referencias

IACC. (2026a). *Aplicación práctica y reflexión ética*. Ciencia de Datos, semana 8.

IACC. (2026b). *Trabajo colaborativo en ciencias de datos*. Ciencia de Datos, semana 7.
