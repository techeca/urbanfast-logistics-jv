"""Dashboard exploratorio reutilizable."""
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from .configuracion import DASHBOARDS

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
