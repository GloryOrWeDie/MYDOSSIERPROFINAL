from flask import Flask, render_template, request, send_file, redirect, url_for, flash
from datetime import datetime
import os
import uuid
from pdf_generator import generate_dossier_pdf

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dossier-logement-secret-2024")

GENERATED_DIR = os.path.join(os.path.dirname(__file__), "generated_pdfs")
os.makedirs(GENERATED_DIR, exist_ok=True)


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", now_year=datetime.now().year)


@app.route("/generer", methods=["POST"])
def generer():
    data = {
        # Candidat principal
        "civilite": request.form.get("civilite", ""),
        "prenom": request.form.get("prenom", "").strip(),
        "nom": request.form.get("nom", "").strip(),
        "date_naissance": request.form.get("date_naissance", ""),
        "lieu_naissance": request.form.get("lieu_naissance", "").strip(),
        "nationalite": request.form.get("nationalite", "").strip(),
        "telephone": request.form.get("telephone", "").strip(),
        "email": request.form.get("email", "").strip(),
        # Logement actuel
        "adresse_actuelle": request.form.get("adresse_actuelle", "").strip(),
        "code_postal_actuel": request.form.get("code_postal_actuel", "").strip(),
        "ville_actuelle": request.form.get("ville_actuelle", "").strip(),
        "situation_actuelle": request.form.get("situation_actuelle", ""),
        "loyer_actuel": request.form.get("loyer_actuel", "").strip(),
        # Situation professionnelle
        "situation_pro": request.form.get("situation_pro", ""),
        "profession": request.form.get("profession", "").strip(),
        "employeur": request.form.get("employeur", "").strip(),
        "adresse_employeur": request.form.get("adresse_employeur", "").strip(),
        "type_contrat": request.form.get("type_contrat", ""),
        "date_debut_contrat": request.form.get("date_debut_contrat", ""),
        "salaire_net": request.form.get("salaire_net", "").strip(),
        "autres_revenus": request.form.get("autres_revenus", "").strip(),
        "revenu_total": request.form.get("revenu_total", "").strip(),
        # Logement demandé
        "adresse_logement": request.form.get("adresse_logement", "").strip(),
        "loyer_demande": request.form.get("loyer_demande", "").strip(),
        "date_entree": request.form.get("date_entree", ""),
        "type_logement": request.form.get("type_logement", ""),
        "surface": request.form.get("surface", "").strip(),
        # Garant
        "has_garant": request.form.get("has_garant", "non"),
        "garant_civilite": request.form.get("garant_civilite", ""),
        "garant_prenom": request.form.get("garant_prenom", "").strip(),
        "garant_nom": request.form.get("garant_nom", "").strip(),
        "garant_telephone": request.form.get("garant_telephone", "").strip(),
        "garant_email": request.form.get("garant_email", "").strip(),
        "garant_adresse": request.form.get("garant_adresse", "").strip(),
        "garant_profession": request.form.get("garant_profession", "").strip(),
        "garant_employeur": request.form.get("garant_employeur", "").strip(),
        "garant_salaire": request.form.get("garant_salaire", "").strip(),
        "garant_lien": request.form.get("garant_lien", ""),
        # Documents fournis
        "docs_identite": request.form.getlist("docs_identite"),
        "docs_revenus": request.form.getlist("docs_revenus"),
        "docs_domicile": request.form.getlist("docs_domicile"),
        "docs_emploi": request.form.getlist("docs_emploi"),
    }

    if not data["nom"] or not data["prenom"]:
        flash("Le nom et le prénom sont obligatoires.", "error")
        return redirect(url_for("index"))

    filename = f"dossier_{data['nom'].lower()}_{data['prenom'].lower()}_{uuid.uuid4().hex[:8]}.pdf"
    filepath = os.path.join(GENERATED_DIR, filename)

    try:
        generate_dossier_pdf(data, filepath)
    except Exception as e:
        flash(f"Erreur lors de la génération du PDF : {str(e)}", "error")
        return redirect(url_for("index"))

    return send_file(
        filepath,
        as_attachment=True,
        download_name=filename,
        mimetype="application/pdf",
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
