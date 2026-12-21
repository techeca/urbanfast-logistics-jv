"""Rutas y esquema de entrada compartidos."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "data" / "raw" / "dataset_set_C_logistica_ultima_milla.xlsx"
DASHBOARDS = ROOT / "dashboards"
OUTPUTS = ROOT / "outputs"

COLS = [
    "fecha_registro", "centro_distribucion", "zona_reparto",
    "envios_programados", "envios_entregados", "tiempo_promedio_entrega_hr",
    "incidencias", "costo_operativo_diario", "vehiculos_en_ruta",
    "cumplimiento_plazo",
]
NUMERIC = [
    "envios_programados", "envios_entregados", "tiempo_promedio_entrega_hr",
    "incidencias", "costo_operativo_diario", "vehiculos_en_ruta",
]
