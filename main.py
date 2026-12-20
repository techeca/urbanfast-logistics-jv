"""UrbanFast Logistics - análisis exploratorio y ejecución reproducible."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parent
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


def dashboard(df, kpi, directorio=DASHBOARDS):
    """Dashboard integrado de seis visualizaciones para el caso."""
    directorio = Path(directorio)
    directorio.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", font_scale=1.05)
    navy, teal, orange, slate = "#152D42", "#087E8B", "#C46A31", "#536579"
    fig, axes = plt.subplots(2, 3, figsize=(19, 10.5))
    fig.patch.set_facecolor("#F5F7FA")
    fig.subplots_adjust(left=.065, right=.975, top=.735, bottom=.155,
                        wspace=.35, hspace=.62)

    fig.text(.065, .954, "UrbanFast Logistics | Desempeño de última milla",
             fontsize=23, color=navy, fontweight="bold", va="top")
    periodo = f'{df["fecha_registro"].min():%d/%m/%Y} - {df["fecha_registro"].max():%d/%m/%Y}'
    fig.text(.065, .910, f"{periodo}  •  {kpi['registros']} registros operacionales",
             fontsize=11.5, color=slate, va="top")

    cards = [
        ("Cumplimiento de plazos", f"{kpi['cumplimiento_pct']:.1f} %", "Registros con estado Cumple"),
        ("Tiempo medio", f"{kpi['tiempo_promedio_hr']:.2f} h", "Media de tiempos por registro"),
        ("Tasa de entrega válida", f"{kpi['tasa_entrega_consistente_pct']:.2f} %", f"Solo {kpi['registros_consistentes']} registros consistentes"),
        ("Incidencias", f"{kpi['incidencias']:,}".replace(",", "."), "Total informado"),
        ("Volumen inconsistente", f"{kpi['registros_inconsistentes'] / kpi['registros'] * 100:.1f} %", f"{kpi['registros_inconsistentes']} registros"),
    ]
    for x, (label, value, detail) in zip(np.linspace(.065, .80, len(cards)), cards):
        fig.text(x, .861, label, fontsize=11, fontweight="bold", color=slate)
        fig.text(x, .818, value.replace(".", ",") if "h" in value or "%" in value else value,
                 fontsize=24, fontweight="bold",
                 color=orange if label == "Volumen inconsistente" else navy)
        fig.text(x, .792, detail, fontsize=9.4, color=slate)

    centros = df.groupby("centro_distribucion", sort=True)
    zonas = df.groupby("zona_reparto", sort=True)

    ax = axes[0, 0]
    vals = 100 * centros["cumple"].mean()
    ax.bar(vals.index, vals, color=teal, width=.65)
    ax.bar_label(ax.containers[0], fmt="%.1f%%", padding=3, fontsize=10)
    ax.set(ylim=(0, 100), ylabel="Registros que cumplen (%)",
           title="Cumplimiento por centro")

    ax = axes[0, 1]
    vals = zonas["tiempo_promedio_entrega_hr"].mean()
    ax.bar(vals.index, vals, color=teal, width=.65)
    ax.bar_label(ax.containers[0], fmt="%.2f h", padding=3, fontsize=10)
    ax.set(ylim=(0, max(vals)*1.23), ylabel="Tiempo promedio (h)",
           title="Tiempo de entrega por zona")

    ax = axes[0, 2]
    mensual = 100 * df.groupby("mes", sort=True)["cumple"].mean()
    ax.plot(mensual.index, mensual.values, color=teal, marker="o", linewidth=2.3)
    ax.set(ylim=(0, 100), ylabel="Registros que cumplen (%)",
           title="Evolución mensual del cumplimiento")
    ax.tick_params(axis="x", rotation=30)

    ax = axes[1, 0]
    sns.scatterplot(data=df, x="carga_por_vehiculo", y="tiempo_promedio_entrega_hr",
                    hue="cumplimiento_plazo", hue_order=["Cumple", "No cumple"],
                    palette={"Cumple": teal, "No cumple": orange},
                    alpha=.75, s=38, ax=ax)
    ax.set(xlabel="Envíos programados / vehículos en ruta",
           ylabel="Tiempo promedio (h)", title="Carga operativa y tiempo")
    ax.legend(title="", loc="upper right", fontsize=9)

    ax = axes[1, 1]
    vals = centros["incidencias"].mean()
    ax.bar(vals.index, vals, color=teal, width=.65)
    ax.bar_label(ax.containers[0], fmt="%.1f", padding=3, fontsize=10)
    ax.set(ylim=(0, max(vals)*1.25), ylabel="Incidencias por registro",
           title="Incidencias promedio por centro")

    ax = axes[1, 2]
    vals = centros["costo_operativo_diario"].mean() / 1_000_000
    ax.bar(vals.index, vals, color=teal, width=.65)
    ax.bar_label(ax.containers[0], fmt="%.2f", padding=3, fontsize=10)
    ax.set(ylim=(0, max(vals)*1.25), ylabel="Millones de u. m.",
           title="Costo operativo diario medio")

    for ax in axes.flat:
        ax.set_facecolor("white")
        ax.title.set_fontweight("bold")
        ax.title.set_color(navy)
        ax.grid(axis="y", color="#DDE3EA", linewidth=.8)
        ax.grid(axis="x", visible=False)
        sns.despine(ax=ax)

    fig.text(.065, .058, "Nota: cumplimiento = porcentaje de registros con estado Cumple; no porcentaje de paquetes a tiempo. "
             "La tasa de entrega se calcula solo para registros consistentes.",
             color=slate, fontsize=10)
    fig.text(.065, .032, "Costos en unidades monetarias no especificadas por el dataset. Los meses de cobertura parcial "
             "deben interpretarse con cautela. Fuente: dataset oficial del caso.",
             color=slate, fontsize=10)
    ruta = directorio / "dashboard_exploratorio.png"
    fig.savefig(ruta, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    return ruta


def main():
    parser = argparse.ArgumentParser(description="Análisis operacional UrbanFast")
    parser.add_argument("--dataset", type=Path, default=DATASET,
                        help="Ruta del archivo Excel de entrada")
    parser.add_argument("--output-dir", type=Path, default=ROOT,
                        help="Directorio raíz de dashboards y outputs")
    args = parser.parse_args()
    df = cargar_datos(args.dataset)
    kpi = resumen(df)
    exportar_areas(df, args.output_dir / "outputs")
    ruta = dashboard(df, kpi, args.output_dir / "dashboards")
    print(f"Registros: {len(df)} | Variables originales: {len(COLS)}")
    print(f"Periodo: {df['fecha_registro'].min():%Y-%m-%d} al {df['fecha_registro'].max():%Y-%m-%d}")
    print(f"Duplicados exactos: {df[COLS].duplicated().sum()}")
    print(f"Cumplimiento de plazos: {kpi['cumplimiento_pct']:.2f}%")
    print(f"Tiempo promedio por registro: {kpi['tiempo_promedio_hr']:.2f} h")
    print(f"Registros de volumen inconsistente: {kpi['registros_inconsistentes']}")
    print(f"Tasa de entrega en subconjunto consistente: {kpi['tasa_entrega_consistente_pct']:.2f}%")
    print()
    print(df.groupby("centro_distribucion").agg(
        registros=("cumple", "size"),
        cumplimiento_pct=("cumple", lambda s: 100 * s.mean()),
        tiempo_hr=("tiempo_promedio_entrega_hr", "mean"),
        incidencias=("incidencias", "mean"),
        costo_diario=("costo_operativo_diario", "mean"),
    ).round(2).to_string())

    print("\nPor zona:")
    print(df.groupby("zona_reparto").agg(
        registros=("cumple", "size"),
        cumplimiento_pct=("cumple", lambda s: 100 * s.mean()),
        tiempo_hr=("tiempo_promedio_entrega_hr", "mean"),
    ).round(2).to_string())
    print("\nRecursos y volumen por estado:")
    print(df.groupby("cumplimiento_plazo")[
        ["envios_programados", "vehiculos_en_ruta", "carga_por_vehiculo"]
    ].mean().round(2).to_string())
    print(f"\nDashboard generado: {ruta.resolve()}")
    print(f"Salidas: {args.output_dir.resolve() / 'outputs'}")


if __name__ == "__main__":
    main()
