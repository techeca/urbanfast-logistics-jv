"""Carga, validación inicial y preparación de variables."""
import numpy as np
import pandas as pd
from .configuracion import DATASET, COLS, NUMERIC

def cargar_datos(ruta_dataset=DATASET):
    """Lee la fuente original sin modificarla y verifica el esquema básico."""
    df = pd.read_excel(ruta_dataset)
    faltantes = set(COLS) - set(df.columns)
    if faltantes:
        raise ValueError(f"Faltan columnas requeridas: {sorted(faltantes)}")

    df = df[COLS].copy()
    if df.empty:
        raise ValueError("El dataset no contiene registros.")
    df["fecha_registro"] = pd.to_datetime(df["fecha_registro"], errors="coerce")
    for col in NUMERIC:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    for col in ["centro_distribucion", "zona_reparto", "cumplimiento_plazo"]:
        df[col] = df[col].astype("string").str.strip().replace("", pd.NA)
    if df.isna().any().any():
        raise ValueError("Existen datos faltantes o no convertibles. Revisar su calidad.")
    if not np.isfinite(df[NUMERIC].to_numpy()).all() or (df[NUMERIC] < 0).any().any():
        raise ValueError("Existen valores numéricos no finitos o negativos.")
    if not set(df["cumplimiento_plazo"]).issubset({"Cumple", "No cumple"}):
        raise ValueError("Existen categorías de cumplimiento no reconocidas.")

    # No corregimos ni eliminamos los registros inconsistentes.
    df["volumen_consistente"] = (
        (df["envios_programados"] > 0)
        & (df["envios_entregados"] <= df["envios_programados"])
    )
    df["tasa_entrega_pct"] = (
        100 * df["envios_entregados"] / df["envios_programados"].where(df["volumen_consistente"])
    )
    df["cumple"] = df["cumplimiento_plazo"].eq("Cumple")
    df["carga_por_vehiculo"] = (
        df["envios_programados"] / df["vehiculos_en_ruta"].where(df["vehiculos_en_ruta"] > 0)
    )
    df["mes"] = df["fecha_registro"].dt.to_period("M").astype(str)
    return df.sort_values("fecha_registro", kind="stable").reset_index(drop=True)
