"""Controles sobre fuente oficial y escenarios artificiales de errores."""
import tempfile
import unittest
from pathlib import Path
import hashlib

import pandas as pd
from src.configuracion import DATASET
from src.calidad import evaluar_calidad, ejecutar_auditoria

class TestCalidad(unittest.TestCase):
    def test_fuente_oficial(self):
        antes = hashlib.sha256(DATASET.read_bytes()).hexdigest()
        a = evaluar_calidad(DATASET)
        self.assertEqual(len(a["detalle"]), 200)
        self.assertEqual(int(a["exceso"].sum()), 85)
        self.assertEqual(int(a["comparables"].sum()), 115)
        r = a["resumen"].set_index("indicador")["valor"]
        self.assertEqual(r["Celdas faltantes en esquema requerido"], 0)
        self.assertEqual(r["Filas exactamente duplicadas (adicionales)"], 0)
        self.assertAlmostEqual(r["Razon bruta entregados/programados (%)"], 96.34294155524412)
        self.assertAlmostEqual(r["Razon subconjunto comparable (%)"], 63.13387697791219)
        self.assertFalse(a["bloquea_analisis"])
        self.assertEqual(hashlib.sha256(DATASET.read_bytes()).hexdigest(), antes)

    def test_errores_sinteticos(self):
        # La prueba usa una copia temporal, nunca los datos oficiales.
        df = pd.read_excel(DATASET).head(8).copy()
        df["envios_programados"] = df["envios_programados"].astype(object)
        df["fecha_registro"] = df["fecha_registro"].astype(object)
        df["incidencias"] = df["incidencias"].astype(float)
        df.loc[0, "envios_programados"] = None
        df.loc[1, "envios_programados"] = "inválido"
        df.loc[2, "fecha_registro"] = "fecha incorrecta"
        df.loc[3, "zona_reparto"] = "no definida"
        df.loc[4, "incidencias"] = -1
        df.loc[5, "incidencias"] = 1.5
        df.loc[6, "vehiculos_en_ruta"] = 0
        df.loc[7, "envios_programados"] = 0
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "prueba.xlsx"
            df.to_excel(ruta, index=False)
            a = ejecutar_auditoria(ruta, tmp)
            for i, col in enumerate(["datos_faltantes", "numero_invalido", "fecha_invalida",
                                      "categoria_invalida", "valor_negativo", "conteo_no_entero",
                                      "vehiculos_cero", "programados_cero"]):
                self.assertTrue(a["detalle"].loc[i, col], col)
            self.assertTrue(a["bloquea_analisis"])
            self.assertTrue((Path(tmp)/"outputs/calidad_resumen.csv").exists())
            self.assertFalse((Path(tmp)/"dashboards/dashboard_calidad.png").exists())

    def test_esquema_ausente_y_duplicados(self):
        df = pd.read_excel(DATASET).head(2).drop(columns="incidencias")
        df = pd.concat([df, df.iloc[[0]]], ignore_index=True)
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "prueba.xlsx"
            df.to_excel(ruta, index=False)
            a = evaluar_calidad(ruta)
            self.assertIn("incidencias", a["columnas_ausentes"])
            self.assertEqual(int(a["detalle"]["duplicado_exacto"].sum()), 2)
            self.assertTrue(a["bloquea_analisis"])

if __name__ == "__main__":
    unittest.main()
