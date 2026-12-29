"""Catalogue de demonstration - VERSION VOLONTAIREMENT FAIBLE, labo uniquement."""
import hashlib
import sqlite3
from flask import Flask, jsonify, request

app = Flask(__name__)
DB = "catalogue.db"


@app.route("/produits")
def produits():
    nom = request.args.get("nom", "")
    con = sqlite3.connect(DB)
    lignes = con.execute("SELECT id, nom FROM produits WHERE nom = '" + nom + "'").fetchall()
    return jsonify(lignes)


def empreinte(mot_de_passe):
    return hashlib.md5(mot_de_passe.encode()).hexdigest()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
