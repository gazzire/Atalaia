import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import central, idioma, motor, relatorio


class T(unittest.TestCase):
    def tearDown(self):
        idioma.usar("pt")

    def test_tudo_traduzido(self):
        textos = [r[3] for r in motor.RULES] + [x for par in central.PODE.values() for x in par]
        textos += list(relatorio.ADVICE.values()) + list(relatorio.CAPS.values())
        self.assertEqual([t for t in textos if t not in idioma.EN], [])

    def test_relatorio_em_ingles(self):
        idioma.usar("en")
        scan = motor.Scan()
        scan.file("a.sh", b"rm -rf /\n")
        texto = relatorio.markdown(scan, "x", *scan.finish())
        self.assertIn("RED", texto)
        self.assertIn("Deletes or destroys", texto)
        self.assertNotIn("Recomendação", texto)


if __name__ == "__main__":
    unittest.main()
