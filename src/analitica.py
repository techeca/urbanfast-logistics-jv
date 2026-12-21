"""Indicadores, estadísticas descriptivas y correlaciones exploratorias."""
import numpy as np
import pandas as pd
from scipy import stats
from joblib import Parallel, delayed

def resumen(df):
    """Métricas agregadas; la tasa de entrega usa exclusivamente volúmenes consistentes."""
    validos = df.loc[df["volumen_consistente"]]
    denominador = validos["envios_programados"].sum()
    tasa = 100 * validos["envios_entregados"].sum() / denominador if denominador else np.nan
    return {
        "registros": len(df),
        "cumplimiento_pct": 100 * df["cumple"].mean(),
        "tiempo_promedio_hr": df["tiempo_promedio_entrega_hr"].mean(),
        "tasa_entrega_consistente_pct": tasa,
        "registros_consistentes": len(validos),
        "registros_inconsistentes": len(df) - len(validos),
        "incidencias": int(df["incidencias"].sum()),
        "costo_promedio_diario": df["costo_operativo_diario"].mean(),
    }


def comparacion_centros(df):
    """Indicadores operacionales comparables por centro."""
    return df.groupby("centro_distribucion", sort=True).agg(
        registros=("cumple", "size"),
        cumplimiento_pct=("cumple", lambda s: 100 * s.mean()),
        tiempo_hr=("tiempo_promedio_entrega_hr", "mean"),
        incidencias=("incidencias", "mean"),
        costo_diario=("costo_operativo_diario", "mean"),
    )


def comparacion_zonas(df):
    """Indicadores operacionales comparables por zona."""
    return df.groupby("zona_reparto", sort=True).agg(
        registros=("cumple", "size"),
        cumplimiento_pct=("cumple", lambda s: 100 * s.mean()),
        tiempo_hr=("tiempo_promedio_entrega_hr", "mean"),
    )


def comparacion_estado(df):
    """Carga y recursos por estado de cumplimiento."""
    return df.groupby("cumplimiento_plazo", sort=True)[
        ["envios_programados", "vehiculos_en_ruta", "carga_por_vehiculo"]
    ].mean()


def estadisticas_tiempos(valores):
    """Media, desviación muestral y percentiles de tiempos finitos con NumPy."""
    x = np.asarray(valores, dtype=float)
    x = x[np.isfinite(x)]
    if x.size == 0:
        return dict(n=0, media_hr=np.nan, desv_muestral_hr=np.nan,
                    p25_hr=np.nan, mediana_hr=np.nan, p75_hr=np.nan)
    q25, q50, q75 = np.percentile(x, [25, 50, 75])
    return dict(n=int(x.size), media_hr=float(np.mean(x)),
                desv_muestral_hr=float(np.std(x, ddof=1)) if x.size > 1 else np.nan,
                p25_hr=float(q25), mediana_hr=float(q50), p75_hr=float(q75))


def _estadisticas_grupo(centro, valores):
    return {"centro_distribucion": centro, **estadisticas_tiempos(valores)}


def estadisticas_por_centro(df, n_jobs=2):
    """Calcula estadísticas independientes por centro con Joblib.

    El orden de salida es estable. n_jobs=1 permite ejecutar en serie.
    """
    tareas = [(str(centro), grupo["tiempo_promedio_entrega_hr"].to_numpy(dtype=float))
              for centro, grupo in df.groupby("centro_distribucion", sort=True)]
    resultados = Parallel(n_jobs=n_jobs, prefer="threads")(
        delayed(_estadisticas_grupo)(centro, valores)
        for centro, valores in tareas
    )
    return pd.DataFrame(resultados)


def correlacion_spearman(df, x, y):
    """Asociación monótona exploratoria; omite pares no finitos.

    Si faltan pares suficientes o alguna variable es constante no se calcula.
    El valor p es orientativo: no se ha comprobado independencia temporal.
    """
    a = df[x].to_numpy(dtype=float, na_value=np.nan)
    b = df[y].to_numpy(dtype=float, na_value=np.nan)
    mask = np.isfinite(a) & np.isfinite(b)
    a, b = a[mask], b[mask]
    r, p = np.nan, np.nan
    if len(a) >= 3 and np.unique(a).size > 1 and np.unique(b).size > 1:
        resultado = stats.spearmanr(a, b)
        r, p = float(resultado.statistic), float(resultado.pvalue)
    return {"variable_x": x, "variable_y": y, "n_pares": int(len(a)),
            "rho_spearman": r, "p_valor": p}


def analizar_correlaciones(df):
    return pd.DataFrame([
        correlacion_spearman(df, "carga_por_vehiculo", "tiempo_promedio_entrega_hr"),
        correlacion_spearman(df, "carga_por_vehiculo", "cumple"),
        correlacion_spearman(df, "incidencias", "tiempo_promedio_entrega_hr"),
    ])
