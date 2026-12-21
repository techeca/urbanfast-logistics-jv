# Diccionario de datos

**Proyecto:** UrbanFast Logistics S. A.  
**Fuente:** [dataset oficial](../data/raw/dataset_set_C_logistica_ultima_milla.xlsx).  
**Alcance:** 200 registros operacionales y 10 variables originales (1 de febrero al 19 de agosto de 2025).

## Variables originales

El tipo indicado corresponde al dato esperado tras la validación realizada por el script principal; los conteos y las magnitudes se conservan sin modificar.

| Variable | Tipo esperado | Unidad o dominio | Descripción |
|---|---|---|---|
| `fecha_registro` | Fecha | AAAA-MM-DD | Fecha del registro operacional. |
| `centro_distribucion` | Categórica | CD Centro, CD Norte, CD Sur | Centro responsable del registro. |
| `zona_reparto` | Categórica | Rural, Suburbana, Urbana | Clasificación territorial del reparto. |
| `envios_programados` | Numérica entera | Envíos | Cantidad de envíos programados informada. |
| `envios_entregados` | Numérica entera | Envíos | Cantidad de envíos entregados informada. |
| `tiempo_promedio_entrega_hr` | Numérica decimal | Horas | Tiempo promedio de entrega informado en el registro. |
| `incidencias` | Numérica entera | Incidencias | Cantidad de incidencias informadas. |
| `costo_operativo_diario` | Numérica | Unidades monetarias | Costo operativo diario informado; el dataset no especifica moneda. |
| `vehiculos_en_ruta` | Numérica entera | Vehículos | Cantidad de vehículos en ruta informada. |
| `cumplimiento_plazo` | Categórica | Cumple, No cumple | Estado de cumplimiento reportado para el registro. No permite contar paquetes individuales a tiempo. |

## Variables derivadas

| Variable | Tipo | Regla de cálculo |
|---|---|---|
| `volumen_consistente` | Booleana | Verdadero si programados > 0 y entregados ≤ programados. |
| `tasa_entrega_pct` | Numérica decimal (%) | 100 × entregados / programados, únicamente cuando `volumen_consistente` es verdadero; en caso contrario se registra un valor faltante. |
| `carga_por_vehiculo` | Numérica decimal | Programados / vehículos en ruta; si no hay vehículos, se registra un valor faltante. |
| `cumple` | Booleana | Verdadero si `cumplimiento_plazo` es «Cumple». Variable auxiliar de cálculo. |
| `mes` | Categórica | Año y mes de la fecha (AAAA-MM). Variable auxiliar de agrupación temporal. |

## Definiciones de indicadores

| Indicador | Cálculo | Alcance |
|---|---|---|
| Cumplimiento de plazos (%) | 100 × cantidad de registros con estado Cumple / cantidad de registros | Todos los registros, por grupo cuando corresponde. |
| Tasa de entrega agregada (%) | 100 × suma de entregados / suma de programados | Solo registros con volumen consistente. No es la media de tasas individuales. |
| Tiempo promedio de entrega (h) | Media de `tiempo_promedio_entrega_hr` | Media por registro, no ponderada por paquetes. |
| Carga operativa por vehículo | Programados / vehículos | Carga calculada por registro; las comparaciones promedian estas razones. |
| Incidencias totales | Suma de `incidencias` | Total informado en los registros. |
| Incidencias medias | Media de `incidencias` | Por registro. |
| Costo operativo diario promedio | Media de `costo_operativo_diario` | Unidades monetarias no especificadas, por registro. |

## Archivos de salida

### Área de Operaciones

[operaciones.csv](../outputs/operaciones.csv), 200 registros y 12 columnas en la ejecución oficial.

```text
fecha_registro, centro_distribucion, zona_reparto,
envios_programados, envios_entregados, tiempo_promedio_entrega_hr,
incidencias, vehiculos_en_ruta, cumplimiento_plazo, volumen_consistente,
tasa_entrega_pct, carga_por_vehiculo
```

### Área de Gestión y Control

[gestion_control.csv](../outputs/gestion_control.csv), 200 registros y 6 columnas en la ejecución oficial.

```text
fecha_registro, centro_distribucion, costo_operativo_diario,
cumplimiento_plazo, envios_entregados, volumen_consistente
```

Ambos archivos utilizan punto y coma como delimitador, coma decimal y codificación UTF-8 con BOM. En Python se leen mediante `pd.read_csv(ruta, sep=";", decimal=",")`. Los campos de tasa faltantes se dejan vacíos en el CSV; no equivalen a cero.

### Resultados analíticos adicionales

- [estadisticas_centros.csv](../outputs/estadisticas_centros.csv): centro, número de observaciones válidas, media, desviación estándar muestral (ddof=1), percentil 25, mediana y percentil 75 del tiempo de entrega en horas.
- [correlaciones.csv](../outputs/correlaciones.csv): variables comparadas, pares finitos, coeficiente rho de Spearman y valor p exploratorio. `cumple` se interpreta como 1 (Cumple) o 0 (No cumple). Las correlaciones no se calculan si hay menos de tres pares o una variable es constante.
- [resultados_analiticos.joblib](../outputs/resultados_analiticos.joblib): diccionario persistido con indicadores, tablas estadísticas y huella SHA-256 del dataset utilizado.

## Salidas de evaluación de calidad

- `calidad_resumen.csv`: indicadores de controles sobre el archivo original.
- `calidad_variables.csv`: perfil por variable, tipos, faltantes y extremos IQR para magnitudes numéricas.
- `calidad_registros.csv`: variables originales, fila de Excel, diferencia entre entregados y programados, razón bruta por fila (no KPI validado), banderas booleanas de las reglas y alerta consolidada.
- `calidad_grupos.csv`: dimensión, grupo, registros, número y porcentaje de registros con exceso de entregados.

Consultar [evaluación de calidad](evaluacion_calidad.md).

## Consideraciones de calidad

- La validación inicial identificó 85 registros con más envíos entregados que programados.
- Se mantiene la fuente original y se conserva la totalidad de los registros en ambos archivos de salida.
- Las 85 tasas individuales inconsistentes se dejan sin valor. Se requiere confirmar las definiciones operacionales de entregados y programados antes de corregir o excluir los registros para otros usos.
- No se dispone de identificadores individuales de envíos ni de una definición de moneda; no deben inferirse esos atributos.

Volver a la [documentación principal](../README.md) o consultar el [flujo reproducible](flujo_reproducible.md).
