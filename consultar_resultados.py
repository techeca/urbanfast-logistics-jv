"""Reutiliza resultados analíticos previamente guardados, sin leer el Excel."""
import argparse
from pathlib import Path
import pandas as pd
from src.configuracion import OUTPUTS
from src.salidas import cargar_resultados


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archivo", type=Path,
                        default=OUTPUTS / "resultados_analiticos.joblib")
    args = parser.parse_args()
    # Usar únicamente un archivo generado por el propio proyecto.
    resultado = cargar_resultados(args.archivo)
    print("RESULTADOS RECUPERADOS CON JOBLIB")
    print("SHA-256 de la fuente:", resultado["fuente_sha256"])
    print("\nIndicadores:")
    print(pd.Series(resultado["indicadores"]).round(4).to_string())
    print("\nEstadísticas por centro:")
    print(pd.DataFrame(resultado["estadisticas_centros"]).round(3).to_string(index=False))
    print("\nCorrelaciones:")
    print(pd.DataFrame(resultado["correlaciones"]).round(4).to_string(index=False))
    print("\nLectura del artefacto finalizada. No se recalculó el análisis.")


if __name__ == "__main__":
    main()
