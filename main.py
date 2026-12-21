"""UrbanFast Logistics - orquestador del análisis modular."""
import argparse
from pathlib import Path

from src.configuracion import ROOT, DATASET, COLS
from src.datos import cargar_datos
from src.calidad import ejecutar_auditoria
from src.analitica import (
    resumen, comparacion_centros, comparacion_zonas, comparacion_estado,
    estadisticas_por_centro, analizar_correlaciones,
)
from src.visualizacion import dashboard
from src.salidas import exportar_areas, exportar_estadisticas, guardar_resultados


def ejecutar_analisis(dataset=DATASET, directorio=ROOT, n_jobs=2):
    """Ejecuta y coordina los módulos sin replicar la lógica de cálculo."""
    directorio = Path(directorio)
    salida = directorio / "outputs"
    auditoria = ejecutar_auditoria(dataset, directorio)
    if auditoria["bloquea_analisis"]:
        raise ValueError("La fuente no supera los controles basales. Revisar outputs/calidad_*.csv.")
    df = cargar_datos(dataset)
    kpi = resumen(df)
    centros = comparacion_centros(df)
    zonas = comparacion_zonas(df)
    estados = comparacion_estado(df)
    estadisticas = estadisticas_por_centro(df, n_jobs=n_jobs)
    correlaciones = analizar_correlaciones(df)

    exportar_areas(df, salida)
    exportar_estadisticas(estadisticas, correlaciones, salida)
    ruta_dashboard = dashboard(df, kpi, directorio / "dashboards")
    ruta_joblib = guardar_resultados(kpi, estadisticas, correlaciones, dataset, salida)
    print(f"Registros: {len(df)} | Variables originales: {len(COLS)}")
    print(f"Periodo: {df['fecha_registro'].min():%Y-%m-%d} al {df['fecha_registro'].max():%Y-%m-%d}")
    print(f"Duplicados exactos: {df[COLS].duplicated().sum()}")
    print(f"Cumplimiento de plazos: {kpi['cumplimiento_pct']:.2f}%")
    print(f"Tiempo promedio por registro: {kpi['tiempo_promedio_hr']:.2f} h")
    print(f"Registros de volumen inconsistente: {kpi['registros_inconsistentes']}")
    print(f"Tasa de entrega en subconjunto consistente: {kpi['tasa_entrega_consistente_pct']:.2f}%")
    print("\nPor centro:\n", centros.round(2).to_string())
    print("\nPor zona:\n", zonas.round(2).to_string())
    print("\nRecursos y volumen por estado:\n", estados.round(2).to_string())
    print("\nEstadísticas de tiempos por centro (NumPy / Joblib):\n",
          estadisticas.round(3).to_string(index=False))
    print("\nCorrelaciones de Spearman (SciPy):\n",
          correlaciones.round(4).to_string(index=False))
    print(f"\nDashboard generado: {ruta_dashboard.resolve()}")
    print(f"Resultados persistidos con Joblib: {ruta_joblib.resolve()}")
    print(f"Salidas: {salida.resolve()}")
    return kpi, estadisticas, correlaciones


def main():
    parser = argparse.ArgumentParser(description="Análisis operacional UrbanFast")
    parser.add_argument("--dataset", type=Path, default=DATASET,
                        help="Ruta del archivo Excel de entrada")
    parser.add_argument("--output-dir", type=Path, default=ROOT,
                        help="Directorio raíz de dashboards y outputs")
    parser.add_argument("--n-jobs", type=int, default=2,
                        help="Tareas simultáneas Joblib (1 = ejecución en serie)")
    args = parser.parse_args()
    if args.n_jobs < 1:
        parser.error("--n-jobs debe ser mayor o igual a 1")
    ejecutar_analisis(args.dataset, args.output_dir, args.n_jobs)


if __name__ == "__main__":
    main()
