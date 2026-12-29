"""Catalogue de demonstration - version durcie."""
import hashlib
import os
import sqlite3
from flask import Flask, jsonify, request


def empreinte(mot_de_passe, sel=None):
    sel = sel or os.urandom(16)
    cle = hashlib.scrypt(mot_de_passe.encode(), salt=sel, n=2**14, r=8, p=1)
    return sel.hex() + ":" + cle.hex()


def creer_app(db=None):
    app = Flask(__name__)
    chemin = db or os.environ.get("DB_PATH", "/tmp/catalogue.db")

    def connexion():
        con = sqlite3.connect(chemin)
        con.execute("CREATE TABLE IF NOT EXISTS produits (id INTEGER PRIMARY KEY, nom TEXT)")
        return con

    @app.get("/sante")
    def sante():
        return jsonify(statut="ok")

    @app.get("/produits")
    def produits():
        nom = request.args.get("nom", "")
        if len(nom) > 64:
            return jsonify(erreur="nom trop long"), 400
        con = connexion()
        try:
            return jsonify(con.execute("SELECT id, nom FROM produits WHERE nom = ?", (nom,)).fetchall())
        finally:
            con.close()

    @app.after_request
    def entetes(rep):
        rep.headers["X-Content-Type-Options"] = "nosniff"
        rep.headers["Content-Security-Policy"] = "default-src 'none'"
        return rep

    return app
