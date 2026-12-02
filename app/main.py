
from flask import Flask, request, jsonify, render_template

from app.model_loader import charger_modele
from app.recommendation import generer_recommandations


# Initialiser l'application
app = Flask(__name__)

# Charger le modèle une seule fois au démarrage
modele = charger_modele()


@app.route("/", methods=["GET"])
def accueil():
    return render_template("index.html")


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "message": "API de recommandation musicale opérationnelle"
    })


@app.route("/recommander", methods=["POST"])
def recommander():

    donnees = request.get_json()

    if not donnees or "chansons" not in donnees:
        return jsonify({
            "erreur": "Veuillez fournir une liste de chansons."
        }), 400

    chansons = donnees["chansons"]

    if not isinstance(chansons, list) or not chansons:
        return jsonify({
            "erreur": "La liste de chansons doit être non vide."
        }), 400

    try:
        resultat = generer_recommandations(modele, chansons)

        recommandations = [
            {
                "chanson": chanson,
                "score": round(float(score), 4)
            }
            for chanson, score in resultat["recommandations"]
        ]

        return jsonify({
            "recommandations": recommandations,
            "chansons_reconnues": resultat["chansons_reconnues"],
            "chansons_introuvables": resultat["chansons_introuvables"]
        })

    except ValueError as erreur:
        return jsonify({"erreur": str(erreur)}), 400


if __name__ == "__main__":
    app.run(debug=True)
