"""Exportación de resultados tabulares y persistencia analítica."""
from pathlib import Path
import hashlib
from joblib import dump, load
from .configuracion import OUTPUTS

def exportar_areas(df, directorio=OUTPUTS):
    """Entrega archivos separados sin cambiar la información original."""
    directorio = Path(directorio)
    directorio.mkdir(parents=True, exist_ok=True)
    operaciones = [
        "fecha_registro", "centro_distribucion", "zona_reparto",
        "envios_programados", "envios_entregados", "tiempo_promedio_entrega_hr",
        "incidencias", "vehiculos_en_ruta", "cumplimiento_plazo",
        "volumen_consistente", "tasa_entrega_pct", "carga_por_vehiculo",
    ]
    gestion = [
        "fecha_registro", "centro_distribucion", "costo_operativo_diario",
        "cumplimiento_plazo", "envios_entregados", "volumen_consistente",
    ]
    df[operaciones].to_csv(
        directorio / "operaciones.csv", index=False, encoding="utf-8-sig", sep=";",
        decimal=",", date_format="%Y-%m-%d"
    )
    df[gestion].to_csv(
        directorio / "gestion_control.csv", index=False, encoding="utf-8-sig", sep=";",
        decimal=",", date_format="%Y-%m-%d"
    )


def exportar_estadisticas(estadisticas, correlaciones, directorio=OUTPUTS):
    """Mantiene los dos CSV originales y agrega dos productos analíticos."""
    directorio = Path(directorio)
    directorio.mkdir(parents=True, exist_ok=True)
    for df, nombre in [(estadisticas, "estadisticas_centros.csv"),
                       (correlaciones, "correlaciones.csv")]:
        df.to_csv(directorio / nombre, index=False, encoding="utf-8-sig",
                  sep=";", decimal=",")


def guardar_resultados(kpi, estadisticas, correlaciones, dataset, directorio=OUTPUTS):
    """Guarda un artefacto Joblib con indicadores y análisis ya calculados."""
    directorio = Path(directorio)
    directorio.mkdir(parents=True, exist_ok=True)
    fuente = Path(dataset)
    # Sin marcas de tiempo ni rutas absolutas para facilitar la reproducibilidad.
    resultado = {
        "fuente_sha256": hashlib.sha256(fuente.read_bytes()).hexdigest(),
        "indicadores": {k: v.item() if hasattr(v, "item") else v for k, v in kpi.items()},
        "estadisticas_centros": estadisticas.to_dict(orient="records"),
        "correlaciones": correlaciones.to_dict(orient="records"),
    }
    ruta = directorio / "resultados_analiticos.joblib"
    dump(resultado, ruta, compress=3)
    return ruta


def cargar_resultados(ruta):
    """Recupera un artefacto de confianza generado por este proyecto.

    No cargar archivos Joblib de origen desconocido: la deserialización puede
    ejecutar código.
    """
    return load(ruta)
