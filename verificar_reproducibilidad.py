"""Prueba analítica: dos ejecuciones idénticas y actualización controlada."""
import argparse
import hashlib
import os
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

ROOT = Path(__file__).resolve().parent
DATASET = ROOT / "data/raw/dataset_set_C_logistica_ultima_milla.xlsx"
ARCHIVOS = (
    "outputs/operaciones.csv",
    "outputs/gestion_control.csv",
    "dashboards/dashboard_exploratorio.png",
    "outputs/estadisticas_centros.csv",
    "outputs/correlaciones.csv",
    "outputs/resultados_analiticos.joblib",
    "outputs/calidad_resumen.csv",
    "outputs/calidad_variables.csv",
    "outputs/calidad_registros.csv",
    "outputs/calidad_grupos.csv",
    "dashboards/dashboard_calidad.png",
)


def huella(ruta):
    """Identificador SHA-256 del contenido de un archivo."""
    digest = hashlib.sha256()
    with Path(ruta).open("rb") as archivo:
        for bloque in iter(lambda: archivo.read(1024 * 1024), b""):
            digest.update(bloque)
    return digest.hexdigest()


def huella_codigo():
    """Incluye el orquestador y todos los módulos Python."""
    digest = hashlib.sha256()
    for ruta in [ROOT / "main.py", *sorted((ROOT / "src").glob("*.py"))]:
        digest.update(ruta.relative_to(ROOT).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(bytes.fromhex(huella(ruta)))
    return digest.hexdigest()


def ejecutar(dataset, destino):
    """Ejecuta el mismo pipeline en un proceso independiente."""
    subprocess.run(
        [sys.executable, str(ROOT / "main.py"), "--dataset", str(dataset),
         "--output-dir", str(destino)],
        cwd=ROOT, env={**os.environ, "MPLBACKEND": "Agg"},
        check=True, capture_output=False
    )


def verificar(dataset):
    dataset = dataset.resolve()
    fuente_antes = huella(dataset)
    codigo_antes = huella_codigo()
    print(f"Python: {sys.version.split()[0]}", flush=True)
    for paquete in ("pandas", "numpy", "matplotlib", "seaborn", "openpyxl", "scipy", "joblib"):
        print(f"{paquete}: {version(paquete)}", flush=True)
    print(f"SHA-256 del dataset: {fuente_antes}", flush=True)
    print(f"SHA-256 del conjunto main.py y src/: {codigo_antes}", flush=True)

    with TemporaryDirectory(prefix="urbanfast_") as temporal:
        carpeta = Path(temporal)
        run1, run2 = carpeta / "ejecucion_1", carpeta / "ejecucion_2"
        print("\n=== EJECUCIÓN 1 ===", flush=True)
        ejecutar(dataset, run1)
        print("\n=== EJECUCIÓN 2 ===", flush=True)
        ejecutar(dataset, run2)

        print("\n=== VERIFICACIÓN DE RESULTADOS ===", flush=True)
        comparaciones = []
        for nombre in ARCHIVOS:
            hash1, hash2 = huella(run1 / nombre), huella(run2 / nombre)
            coincide = hash1 == hash2
            comparaciones.append(coincide)
            print(f"{nombre}: {'COINCIDE' if coincide else 'DIFIERE'}")
            print(f"  SHA-256 ejecución 1: {hash1}")
            print(f"  SHA-256 ejecución 2: {hash2}")

        # Prueba funcional, no nuevos datos reales: copia una fila, asigna
        # la siguiente fecha y genera un Excel temporal sin modificar la fuente.
        original = pd.read_excel(dataset)
        fechas = pd.to_datetime(original["fecha_registro"], errors="raise")
        fila_prueba = original.tail(1).copy()
        fila_prueba["fecha_registro"] = fechas.max() + pd.Timedelta(days=1)
        simulada = pd.concat([original, fila_prueba], ignore_index=True)
        ruta_prueba = carpeta / "actualizacion_sintetica.xlsx"
        simulada.to_excel(ruta_prueba, index=False)
        print("\n=== PRUEBA CONTROLADA CON UN REGISTRO SINTÉTICO ===", flush=True)
        destino_prueba = carpeta / "actualizacion"
        ejecutar(ruta_prueba, destino_prueba)
        op = pd.read_csv(destino_prueba / ARCHIVOS[0], sep=";", decimal=",")
        gc = pd.read_csv(destino_prueba / ARCHIVOS[1], sep=";", decimal=",")
        actualizacion_ok = len(op) == len(gc) == len(original) + 1
        fuente_intacta = huella(dataset) == fuente_antes
        codigo_intacto = huella_codigo() == codigo_antes
        grafico_generado = (destino_prueba / ARCHIVOS[2]).is_file()

        print("\n=== RESUMEN FINAL ===")
        print(f"Archivos idénticos: {sum(comparaciones)}/{len(ARCHIVOS)}")
        print(f"Registros oficiales: {len(original)}")
        print(f"Registros prueba sintética (Operaciones): {len(op)}")
        print(f"Registros prueba sintética (Gestión y Control): {len(gc)}")
        print(f"Dashboard actualizado: {'SÍ' if grafico_generado else 'NO'}")
        print(f"Dataset original intacto: {'SÍ' if fuente_intacta else 'NO'}")
        print(f"Código original intacto: {'SÍ' if codigo_intacto else 'NO'}")
        correcto = all(comparaciones) and actualizacion_ok and fuente_intacta and codigo_intacto and grafico_generado
        print(f"RESULTADO: {'PRUEBA SUPERADA' if correcto else 'REVISAR DIFERENCIAS'}")
        if not correcto:
            raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=DATASET)
    verificar(parser.parse_args().dataset)
