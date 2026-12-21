# Evaluación de calidad del dataset

## Propósito y alcance

La evaluación se realiza sobre el Excel original, antes de cualquier preparación. Se inspeccionan completitud, unicidad, validez del esquema y tipos, dominios conocidos, coherencia de los conteos, continuidad de fechas y valores atípicos. Los dominios de centros, zonas y cumplimiento corresponden al caso oficial; deben actualizarse de forma controlada si cambia el negocio. Se conservan los datos originales, la huella SHA-256, la fila de origen en Excel y los motivos de alerta.

La evaluación de fuentes y la comunicación transparente de las limitaciones son parte de un análisis responsable (IACC, 2026a).

## Resultados de la auditoría oficial

Fuente: dataset_set_C_logistica_ultima_milla.xlsx. 200 registros, 10 variables, 2000 celdas requeridas. Período: 1 de febrero a 19 de agosto de 2025.

| Control | Resultado |
|---|---:|
| Columnas requeridas ausentes | 0 |
| Celdas faltantes | 0 |
| Completitud | 100 % |
| Filas exactamente duplicadas adicionales | 0 |
| Filas de clave fecha–centro–zona repetida | 0 |
| Fechas, números y categorías inválidos | 0 |
| Valores numéricos negativos y conteos fraccionarios | 0 |
| Registros con envíos programados o vehículos iguales a cero | 0 |
| Registros con valores atípicos por IQR 1,5 | 0 |
| Días sin registro en el período observado | 0 |
| Registros con entregados > programados | 85 (42,5 %) |
| Registros con volumen comparable | 115 (57,5 %) |

No se detectan extremos por el criterio univariado de Tukey: Q1 − 1,5 × IQR y Q3 + 1,5 × IQR. Esto no demuestra que todos los datos sean correctos. El cero en incidencias es una observación admisible, no un dato faltante.

### Coherencia de volúmenes

Si los envíos entregados corresponden al mismo conjunto programado en cada registro, entregados no puede exceder programados. En 85 filas ocurre lo contrario. No se conoce si el exceso corresponde a errores de captura, arrastre de pendientes u otra definición operacional. El área de Operaciones debe confirmar la relación entre ambos campos.

| Grupo | Registros | Con exceso | Porcentaje dentro del grupo |
|---|---:|---:|---:|
| CD Centro | 70 | 26 | 37,14 % |
| CD Norte | 72 | 29 | 40,28 % |
| CD Sur | 58 | 30 | 51,72 % |
| Rural | 65 | 25 | 38,46 % |
| Suburbana | 64 | 32 | 50,00 % |
| Urbana | 71 | 28 | 39,44 % |

El CD Sur y la zona suburbana ameritan prioridad de revisión de calidad, no atribución de bajo desempeño. Los grupos se calculan con denominadores propios; no se suman los porcentajes. El gráfico de dispersión muestra los registros sobre la diagonal entregados = programados.

![Dashboard de calidad](../dashboards/dashboard_calidad.png)

La razón bruta de las sumas es 96,34 %, pero no constituye una tasa global confiable. En el subconjunto de 115 filas comparables, la razón es 63,13 %. La diferencia de 33,21 puntos porcentuales demuestra sensibilidad a la inconsistencia; no representa una pérdida ni una corrección confirmada. El subconjunto excluido podría no ser aleatorio, por lo que 63,13 % tampoco es generalizable al total.

## Limitaciones y tratamiento

- Preservar todos los registros y marcar los casos que requieren conciliación. No sustituir valores, truncar entregados al volumen programado ni eliminar indiscriminadamente filas. Mantener la tasa individual de entrega vacía cuando la regla de coherencia no se cumple.
- No confundir la proporción de registros con estado Cumple (50 %) con el porcentaje de paquetes entregados a tiempo: no hay fechas individuales de compromiso y entrega.
- Los centros y las zonas no tienen registros para todas las combinaciones en cada día. La continuidad de las fechas del archivo no prueba cobertura completa. Agosto termina el día 19.
- No se informa moneda, componentes del costo, distancia o capacidad de vehículos; las comparaciones de costos y productividad son descriptivas. Los promedios de tiempo por registro no son promedios ponderados por paquetes.
- No imputar faltantes automáticamente. Si aparecen, revisar su origen y pertinencia antes de elegir tratamiento; no sustituir ausencia por cero. Los errores estructurales, categorías desconocidas, duplicados exactos o claves repetidas bloquean el análisis hasta revisar la fuente. Ceros de denominador y alertas de volumen o IQR se reportan: no se convierten en tasas válidas ni en errores confirmados.
- Proponer conciliación mediante identificadores de envíos, fechas de programación/entrega, pendientes previos y definiciones de negocio; acordar con Operaciones reglas y responsables. Gestión y Control debe validar moneda y costo unitario. Versionar cualquier corrección y repetir auditoría.

## Reproducción y evidencia

Desde la raíz del repositorio, con el entorno virtual activo:

```bash
python main.py
python -m unittest discover -s tests -v
python verificar_reproducibilidad.py
```

La función externa src/calidad.py se ejecuta en main.py y en el notebook antes de cargar/preparar datos. Genera:

- [calidad_resumen.csv](../outputs/calidad_resumen.csv): indicadores.
- [calidad_variables.csv](../outputs/calidad_variables.csv): tipos, faltantes, mínimos, máximos, cuartiles y extremos.
- [calidad_registros.csv](../outputs/calidad_registros.csv): todos los registros y banderas, con número de fila del Excel (encabezado en fila 1).
- [calidad_grupos.csv](../outputs/calidad_grupos.csv): frecuencia y proporción por grupo.
- [dashboard_calidad.png](../dashboards/dashboard_calidad.png): visualización complementaria al dashboard operacional.

Para nuevas fuentes usar un directorio independiente mediante --output-dir; una auditoría bloqueada conserva los CSV de diagnóstico pero no genera un nuevo dashboard ni análisis operacional. Evitar confundir archivos generados en ejecuciones previas con resultados de una fuente rechazada. Las pruebas sintéticas se realizan en archivos temporales.

## Referencia

IACC. (2026a). *Aplicación práctica y reflexión ética*. Ciencia de Datos, semana 8.
