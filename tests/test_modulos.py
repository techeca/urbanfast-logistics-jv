"""Pruebas de componentes y de reutilización del artefacto."""
import tempfile
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
from src.configuracion import DATASET
from src.datos import cargar_datos
from src.analitica import (resumen, estadisticas_tiempos, estadisticas_por_centro,
                           correlacion_spearman, analizar_correlaciones)
from src.salidas import guardar_resultados, cargar_resultados


class TestModulos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = cargar_datos(DATASET)

    def test_numpy(self):
        r = estadisticas_tiempos([1, 2, 3, np.nan])
        self.assertEqual(r["n"], 3)
        self.assertAlmostEqual(r["media_hr"], 2)
        self.assertAlmostEqual(r["desv_muestral_hr"], 1)
        self.assertAlmostEqual(r["mediana_hr"], 2)

    def test_scipy_asociacion_conocida(self):
        datos = pd.DataFrame({"x": [1, 2, 3, 4, 5], "y": [5, 4, 3, 2, 1]})
        self.assertAlmostEqual(correlacion_spearman(datos, "x", "y")["rho_spearman"], -1)

    def test_scipy_constante(self):
        datos = pd.DataFrame({"x": [1, 1, 1], "y": [1, 2, 3]})
        self.assertTrue(np.isnan(correlacion_spearman(datos, "x", "y")["rho_spearman"]))

    def test_joblib_serie_y_paralelo(self):
        serie = estadisticas_por_centro(self.df, n_jobs=1)
        paralelo = estadisticas_por_centro(self.df, n_jobs=2)
        pd.testing.assert_frame_equal(serie, paralelo)

    def test_joblib_persistencia(self):
        kpi = resumen(self.df)
        centros = estadisticas_por_centro(self.df)
        corr = analizar_correlaciones(self.df)
        with tempfile.TemporaryDirectory() as tmp:
            ruta = guardar_resultados(kpi, centros, corr, DATASET, Path(tmp))
            recuperado = cargar_resultados(ruta)
            self.assertEqual(recuperado["indicadores"]["registros"], len(self.df))
            pd.testing.assert_frame_equal(pd.DataFrame(recuperado["estadisticas_centros"]), centros)
            pd.testing.assert_frame_equal(pd.DataFrame(recuperado["correlaciones"]), corr)
            self.assertEqual(len(recuperado["fuente_sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
