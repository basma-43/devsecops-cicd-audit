import os
import sqlite3
import tempfile
import unittest
from app import creer_app, empreinte


class TestApp(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        db = os.path.join(self.dir.name, "t.db")
        self.client = creer_app(db).test_client()
        self.client.get("/produits")
        con = sqlite3.connect(db)
        con.execute("INSERT INTO produits (nom) VALUES (?)", ("l'atlas",))
        con.commit()
        con.close()

    def tearDown(self):
        self.dir.cleanup()

    def test_sante(self):
        self.assertEqual(self.client.get("/sante").status_code, 200)

    def test_apostrophe_traitee_comme_donnee(self):
        r = self.client.get("/produits", query_string={"nom": "l'atlas"})
        self.assertEqual(r.get_json(), [[1, "l'atlas"]])

    def test_entree_trop_longue(self):
        self.assertEqual(self.client.get("/produits", query_string={"nom": "a" * 65}).status_code, 400)

    def test_entetes(self):
        self.assertEqual(self.client.get("/sante").headers["X-Content-Type-Options"], "nosniff")

    def test_empreinte_salee(self):
        self.assertNotEqual(empreinte("x"), empreinte("x"))


if __name__ == "__main__":
    unittest.main()
