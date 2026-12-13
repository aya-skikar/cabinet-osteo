from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "cabinet-secret-key"

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Osteo2026!"


def init_db():
    conn = sqlite3.connect("rendezvous.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rendezvous (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            email TEXT NOT NULL,
            telephone TEXT NOT NULL,
            date TEXT NOT NULL,
            heure TEXT NOT NULL,
            motif TEXT
        )
    """)

    # Ajouter le statut sans supprimer les anciens rendez-vous
    cursor.execute("PRAGMA table_info(rendezvous)")
    columns = [column[1] for column in cursor.fetchall()]

    if "statut" not in columns:
        cursor.execute("""
            ALTER TABLE rendezvous
            ADD COLUMN statut TEXT NOT NULL DEFAULT 'En attente'
        """)

    conn.commit()
    conn.close()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/rendezvous", methods=["POST"])
def rendezvous():
    nom = request.form.get("nom")
    email = request.form.get("email")
    telephone = request.form.get("telephone")
    date = request.form.get("date")
    heure = request.form.get("heure")
    motif = request.form.get("motif", "")

    conn = sqlite3.connect("rendezvous.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO rendezvous
        (nom, email, telephone, date, heure, motif)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (nom, email, telephone, date, heure, motif))

    conn.commit()
    conn.close()

    return """
    <h2>Votre demande a été envoyée avec succès !</h2>
    <a href="/">Retour à l'accueil</a>
    """


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect("/admin")

        return render_template(
            "login.html",
            error="Identifiants incorrects"
        )

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect("/login")


@app.route("/admin")
def admin():
    if not session.get("admin"):
        return redirect("/login")

    conn = sqlite3.connect("rendezvous.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM rendezvous ORDER BY id DESC")
    rendezvous = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) FROM rendezvous")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM rendezvous WHERE statut = 'Confirmé'")
    confirmes = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM rendezvous WHERE statut = 'En attente'")
    attente = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM rendezvous WHERE statut = 'Annulé'")
    annules = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "admin.html",
        rendezvous=rendezvous,
        total=total,
        confirmes=confirmes,
        attente=attente,
        annules=annules
    )


@app.route("/supprimer/<int:id>", methods=["POST"])
def supprimer_rdv(id):
    if not session.get("admin"):
        return redirect("/login")

    conn = sqlite3.connect("rendezvous.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM rendezvous WHERE id = ?", (id,))

    conn.commit()
    conn.close()

    return redirect("/admin")


@app.route("/statut/<int:id>", methods=["POST"])
def modifier_statut(id):
    if not session.get("admin"):
        return redirect("/login")

    statut = request.form.get("statut")

    if statut not in ["Confirmé", "Annulé"]:
        return redirect("/admin")

    conn = sqlite3.connect("rendezvous.db")
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE rendezvous SET statut = ? WHERE id = ?",
        (statut, id)
    )

    conn.commit()
    conn.close()

    return redirect("/admin")


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5001, debug=True)