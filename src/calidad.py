"""Auditoría reproducible de la fuente antes de su preparación analítica."""
from pathlib import Path
import hashlib

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from .configuracion import COLS, NUMERIC, DATASET, ROOT

ENTERAS = ["envios_programados", "envios_entregados", "incidencias", "vehiculos_en_ruta"]
DOMINIOS = {
    "centro_distribucion": {"CD Centro", "CD Norte", "CD Sur"},
    "zona_reparto": {"Rural", "Suburbana", "Urbana"},
    "cumplimiento_plazo": {"Cumple", "No cumple"},
}
GRAIN = ["fecha_registro", "centro_distribucion", "zona_reparto"]


def evaluar_calidad(ruta=DATASET):
    """Evalúa los datos crudos, no imputa ni altera el Excel de origen."""
    raw = pd.read_excel(ruta)
    n = len(raw)
    ausentes = sorted(set(COLS) - set(raw.columns))
    df = raw.reindex(columns=COLS).copy()
    vacios = df.isna() | df.apply(
        lambda s: s.map(lambda v: isinstance(v, str) and not v.strip())
    )
    fechas = pd.to_datetime(df["fecha_registro"], errors="coerce")
    nums = df[NUMERIC].apply(pd.to_numeric, errors="coerce")
    finitos = pd.DataFrame(np.isfinite(nums), index=df.index, columns=NUMERIC)
    cats = {c: df[c].astype("string").str.strip() for c in DOMINIOS}
    categorias_invalidas = pd.DataFrame({
        c: ~cats[c].isin(dominio) & ~vacios[c] for c, dominio in DOMINIOS.items()
    })
    tipos_invalidos = (~finitos & ~vacios[NUMERIC])
    enteros_invalidos = ((nums[ENTERAS] % 1 != 0) & finitos[ENTERAS])
    fechas_invalidas = fechas.isna() & ~vacios["fecha_registro"]
    negativos = (nums < 0) & finitos
    duplicados = raw.duplicated(keep=False)
    clave = pd.DataFrame({"fecha_registro": fechas, **{c: cats[c] for c in GRAIN[1:]}})
    claves_repetidas = clave.duplicated(keep=False) & ~clave.isna().any(axis=1)
    prog, entr = nums["envios_programados"], nums["envios_entregados"]
    vol_evaluable = (finitos["envios_programados"] & finitos["envios_entregados"]
                    & (prog > 0) & (entr >= 0)
                    & ~enteros_invalidos["envios_programados"] & ~enteros_invalidos["envios_entregados"])
    exceso = ((entr > prog) & finitos["envios_programados"] & finitos["envios_entregados"]
              & (prog >= 0) & (entr >= 0))
    comparables = (vol_evaluable & ~exceso)
    flags = pd.DataFrame({
        "datos_faltantes": vacios.any(axis=1),
        "fecha_invalida": fechas_invalidas,
        "numero_invalido": tipos_invalidos.any(axis=1),
        "categoria_invalida": categorias_invalidas.any(axis=1),
        "valor_negativo": negativos.any(axis=1),
        "conteo_no_entero": enteros_invalidos.any(axis=1),
        "duplicado_exacto": duplicados,
        "clave_operacional_repetida": claves_repetidas,
        "programados_cero": prog.eq(0),
        "vehiculos_cero": nums["vehiculos_en_ruta"].eq(0),
        "entregados_superan_programados": exceso,
    })
    # IQR es una alerta exploratoria, no una prueba de error.
    perfil = []
    atipicos = pd.Series(False, index=df.index)
    for col in COLS:
        fila = {"variable": col, "tipo_original": str(raw[col].dtype) if col in raw else "ausente",
                "faltantes": int(vacios[col].sum()), "valores_distintos": int(df[col].nunique()),
                "minimo": np.nan, "maximo": np.nan, "q1": np.nan, "q3": np.nan,
                "limite_inferior_iqr": np.nan, "limite_superior_iqr": np.nan,
                "atipicos_iqr": np.nan}
        if col in NUMERIC:
            s = nums[col].where(finitos[col])
            q1, q3 = s.quantile([.25, .75])
            li, ls = q1 - 1.5 * (q3-q1), q3 + 1.5 * (q3-q1)
            marca = (s < li) | (s > ls)
            atipicos |= marca
            fila.update(minimo=s.min(), maximo=s.max(), q1=q1, q3=q3,
                        limite_inferior_iqr=li, limite_superior_iqr=ls, atipicos_iqr=int(marca.sum()))
        perfil.append(fila)
    flags["atipico_iqr"] = atipicos
    detalle = raw.copy()
    detalle.insert(0, "fila_excel", np.arange(2, n+2))
    detalle["diferencia_entregados_programados"] = entr - prog
    detalle["tasa_bruta_fila_pct"] = 100 * entr / prog.where(vol_evaluable)
    for c in flags:
        detalle[c] = flags[c]
    detalle["con_alerta"] = flags.any(axis=1)
    validos_fecha = fechas.dropna().dt.normalize()
    dias_registrados = validos_fecha.nunique()
    dias_periodo = (validos_fecha.max() - validos_fecha.min()).days + 1 if dias_registrados else 0
    esperadas = n * len(COLS)
    def tasa(mascara):
        denominador = prog[mascara].sum()
        return float(100 * entr[mascara].sum() / denominador) if denominador > 0 else np.nan

    resumen = [
        ("Registros", n),
        ("Columnas originales", len(raw.columns)),
        ("Columnas requeridas ausentes", len(ausentes)),
        ("Celdas faltantes en esquema requerido", int(vacios.sum().sum())),
        ("Completitud (%)", 100 * (1 - vacios.sum().sum() / esperadas) if esperadas else np.nan),
        ("Filas exactamente duplicadas (adicionales)", int(raw.duplicated().sum())),
        ("Filas de clave operacional repetida", int(claves_repetidas.sum())),
        ("Fechas invalidas", int(fechas_invalidas.sum())),
        ("Celdas numericas invalidas", int(tipos_invalidos.sum().sum())),
        ("Categorias invalidas", int(categorias_invalidas.sum().sum())),
        ("Celdas con valores negativos", int(negativos.sum().sum())),
        ("Conteos no enteros", int(enteros_invalidos.sum().sum())),
        ("Registros con programados igual a cero", int(flags["programados_cero"].sum())),
        ("Registros con vehiculos igual a cero", int(flags["vehiculos_cero"].sum())),
        ("Registros atipicos por IQR", int(atipicos.sum())),
        ("Dias sin registros en periodo observado", int(dias_periodo - dias_registrados)),
        ("Registros entregados > programados", int(exceso.sum())),
        ("Registros de volumen comparable", int(comparables.sum())),
        ("Registros con exceso (%)", 100 * exceso.mean() if n else np.nan),
        ("Registros con alguna alerta", int(detalle["con_alerta"].sum())),
        ("Razon bruta entregados/programados (%)", tasa(vol_evaluable)),
        ("Razon subconjunto comparable (%)", tasa(comparables)),
    ]
    resumen = pd.DataFrame(resumen, columns=["indicador", "valor"])
    grupos = []
    for col in ["centro_distribucion", "zona_reparto", "cumplimiento_plazo"]:
        g = pd.DataFrame({"grupo": cats[col].fillna("(sin dato)"), "exceso": exceso})
        g = g.groupby("grupo", sort=True)["exceso"].agg(registros="size", con_exceso="sum").reset_index()
        g.insert(0, "dimension", col)
        g["porcentaje_exceso"] = 100*g["con_exceso"]/g["registros"]
        grupos.append(g)
    grupos = pd.concat(grupos, ignore_index=True)
    # Los errores estructurales/de dominio detienen el análisis, pero no la exportación del diagnóstico.
    criticos = ["datos_faltantes", "fecha_invalida", "numero_invalido", "categoria_invalida",
                "valor_negativo", "conteo_no_entero", "duplicado_exacto", "clave_operacional_repetida"]
    return {"resumen": resumen, "perfil": pd.DataFrame(perfil), "detalle": detalle,
            "grupos": grupos, "exceso": exceso, "comparables": comparables,
            "programados": prog, "entregados": entr,
            "columnas_ausentes": ausentes,
            "fuente_sha256": hashlib.sha256(Path(ruta).read_bytes()).hexdigest(),
            "bloquea_analisis": bool(ausentes or n == 0 or flags[criticos].any().any())}


def dashboard_calidad(auditoria, directorio):
    """Visualiza las alertas de consistencia, sin convertirlas en fallas confirmadas."""
    directorio = Path(directorio)
    directorio.mkdir(parents=True, exist_ok=True)
    grupos = auditoria["grupos"]
    exceso = auditoria["exceso"]
    prog = auditoria["programados"]
    entr = auditoria["entregados"]
    comparables = auditoria["comparables"]
    n = len(exceso)
    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    fig.suptitle("UrbanFast Logistics | Calidad de los datos", fontsize=19, fontweight="bold")
    fig.subplots_adjust(left=.12, right=.96, bottom=.09, top=.88, wspace=.33, hspace=.43)
    ax = axes[0, 0]
    counts = [int(comparables.sum()), int(exceso.sum())]
    otros = n - sum(counts)
    labels = ["Comparables", "Con exceso"]
    colors = ["#297D82", "#C45A38"]
    if otros:
        counts.append(otros); labels.append("Otros no comparables"); colors.append("#8492A6")
    bars = ax.barh(labels, counts, color=colors)
    ax.invert_yaxis()
    ax.bar_label(bars, labels=[f"{c} ({c/n:.1%})" if n else str(c) for c in counts], padding=5)
    ax.set_xlim(0, max(counts + [1])*1.32)
    ax.set_xlabel("Registros")
    ax.set_title("Consistencia de volumen")
    ax = axes[0, 1]
    ax.scatter(prog[~exceso], entr[~exceso], color="#297D82", alpha=.65, s=25, label="Sin exceso detectado")
    ax.scatter(prog[exceso], entr[exceso], color="#C45A38", alpha=.75, s=25, label="Entregados > programados")
    mx = max(1, float(pd.concat([prog, entr]).replace([np.inf, -np.inf], np.nan).max())) if n else 1
    ax.plot([0,mx],[0,mx], "--", color="#505A68", linewidth=1, label="Entregados = programados")
    ax.set_xlabel("Envíos programados"); ax.set_ylabel("Envíos entregados")
    ax.set_title("Relación entre volúmenes")
    ax.legend(fontsize=8, loc="lower right", framealpha=.90)
    for ax, dimension, title in [(axes[1, 0], "centro_distribucion", "Alertas por centro"),
                                  (axes[1, 1], "zona_reparto", "Alertas por zona")]:
        g = grupos[grupos["dimension"] == dimension].sort_values("porcentaje_exceso", ascending=False)
        bars = ax.barh(g["grupo"], g["porcentaje_exceso"], color="#C45A38")
        ax.invert_yaxis()
        ax.bar_label(bars, labels=[f"{p:.1f}% ({a}/{b})" for p,a,b in zip(g["porcentaje_exceso"],g["con_exceso"],g["registros"])], padding=4, fontsize=9)
        ax.set_xlim(0, 125)
        ax.set_xticks([0,25,50,75,100])
        ax.set_xlabel("% de registros del grupo")
        ax.set_title(title)
    for ax in axes.ravel():
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="x", alpha=.15)
        ax.set_axisbelow(True)
    fig.text(.1,.025,"Alerta sujeta a validación de la definición operacional: las entregas podrían incluir pendientes de otros días.",fontsize=9,color="#4B5563")
    ruta = directorio / "dashboard_calidad.png"
    fig.savefig(ruta, dpi=150, facecolor="white", metadata={"Software":"UrbanFast Logistics"})
    plt.close(fig)
    return ruta


def ejecutar_auditoria(ruta=DATASET, directorio=ROOT):
    """Genera evidencia tabular y visual antes de preparar el dataset."""
    a = evaluar_calidad(ruta)
    salida = Path(directorio) / "outputs"
    salida.mkdir(parents=True, exist_ok=True)
    for clave, nombre in [("resumen", "calidad_resumen.csv"), ("perfil", "calidad_variables.csv"),
                           ("detalle", "calidad_registros.csv"), ("grupos", "calidad_grupos.csv")]:
        a[clave].to_csv(salida / nombre, sep=";", decimal=",", encoding="utf-8-sig", index=False)
    print("\n=== AUDITORÍA DE CALIDAD DE LA FUENTE ===")
    print("SHA-256:", a["fuente_sha256"])
    print(a["resumen"].round(2).to_string(index=False))
    print("\nAlertas de volumen por grupo:\n", a["grupos"].round(2).to_string(index=False))
    # Una fuente inválida recibe el diagnóstico, sin generar gráficos potencialmente engañosos.
    if a["bloquea_analisis"]:
        print("REVISAR FUENTE: análisis detenido. Columnas ausentes:", a["columnas_ausentes"])
        return a
    ruta_figura = dashboard_calidad(a, Path(directorio) / "dashboards")
    print("Dashboard de calidad:", ruta_figura.resolve())
    return a
