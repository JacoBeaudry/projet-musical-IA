# Système de recommandation musicale

## 1. Présentation du projet

Ce projet consiste à développer un système de recommandation musicale basé sur les habitudes d'écoute des utilisateurs.

Le système utilise un modèle de Machine Learning afin de trouver des utilisateurs ayant des goûts musicaux similaires et de recommander des chansons susceptibles d'intéresser un utilisateur.

Le modèle retenu est **KNN User-User**, avec `k=50`.

## 2. Technologies utilisées

- **Python** : développement et traitement des données
- **Pandas / NumPy** : manipulation des données
- **Scikit-learn** : entraînement du modèle KNN
- **SciPy** : gestion des matrices creuses
- **Joblib** : sauvegarde et chargement du modèle
- **MLflow** : suivi des expériences et traçabilité du modèle
- **Flask** : développement de l'API REST
- **Gunicorn** : serveur WSGI
- **Docker** : conteneurisation de l'application
- **Postman** : validation des endpoints de l'API

## 3. Structure du projet

```text
projet-musical-IA/
│
├── app/
│   ├── models/
│   │   └── knn_user_user_k50.joblib
│   ├── main.py
│   ├── model_loader.py
│   └── recommendation.py
│
├── notebook/
│   ├── models/
│   ├── mlruns/
│   ├── jalon2_VF.ipynb
│   └── mlflow.db
│
├── tests/
│   └── test_api.py
│
├── Dockerfile
├── requirements.txt
├── README.md
└── .gitignore
```

## 4. Modèle de recommandation

Le système utilise l'approche KNN User-User.

Le fonctionnement général est le suivant :

1. L'utilisateur fournit une liste de chansons.
2. Le système recherche ces chansons dans son catalogue.
3. Un profil utilisateur est construit à partir des chansons reconnues.
4. Le modèle KNN recherche les 50 utilisateurs les plus similaires.
5. Les chansons écoutées par ces utilisateurs sont utilisées pour calculer des scores de recommandation.
6. Les chansons déjà présentes dans le profil sont exclues.
7. Les 10 meilleures recommandations sont retournées.

Le modèle sauvegardé est situé dans `app/models/knn_user_user_k50.joblib`.

Les scores retournés servent à classer les recommandations. Ils ne représentent pas des probabilités.

## 5. Suivi des expériences avec MLflow

MLflow est utilisé pour assurer la traçabilité des expériences et du modèle entraîné.

L'expérience utilisée est :

`Recommandation musicale - Deploiement`

Le modèle final est enregistré sous le nom :

`Modele_KNN_User_User_Serialise`

La base de données MLflow utilisée est située dans :

`notebook/mlflow.db`

Pour consulter l'interface MLflow depuis la racine du projet :

```powershell
.\.venv\Scripts\mlflow.exe ui --backend-store-uri "sqlite:///D:/projet-musical-IA/notebook/mlflow.db" --host 127.0.0.1 --port 5000
```

L'interface est ensuite accessible à l'adresse :

`http://127.0.0.1:5000`

## 6. Installation et lancement avec Docker

### Prérequis

- Docker Desktop installé et fonctionnel.

### Construire l'image Docker

Depuis le répertoire principal du projet :

```powershell
docker build -t recommandation-musicale .
```

### Démarrer le conteneur

```powershell
docker run -d -p 5000:5000 --name api-musicale recommandation-musicale
```

### Vérifier le fonctionnement

```powershell
docker ps
```

Consulter les journaux :

```powershell
docker logs api-musicale
```

L'API est accessible à :

`http://127.0.0.1:5000`

### Arrêter le conteneur

```powershell
docker stop api-musicale
```

### Redémarrer le conteneur

```powershell
docker start api-musicale
```

### Supprimer le conteneur

```powershell
docker rm -f api-musicale
```

## 7. Endpoints de l'API

### GET /

Vérifie que l'API fonctionne.

URL :

`http://127.0.0.1:5000/`

Réponse attendue :

```json
{
  "message": "API de recommandation musicale opérationnelle"
}
```

### POST /recommander

Génère des recommandations musicales à partir d'une liste de chansons.

URL :

`http://127.0.0.1:5000/recommander`

Méthode : `POST`

Format : `JSON`

Exemple de requête :

```json
{
  "chansons": [
    "Baby — Justin Bieber",
    "Gasolina — Daddy Yankee",
    "Danza Kuduro — Don Omar",
    "Tití Me Preguntó — Bad Bunny"
  ]
}
```

Exemple de réponse :

```json
{
  "chansons_introuvables": [],
  "chansons_reconnues": [
    "Baby — Justin Bieber",
    "Gasolina — Daddy Yankee",
    "Danza Kuduro — Don Omar",
    "Tití Me Preguntó — Bad Bunny"
  ],
  "recommandations": [
    {
      "chanson": "Moscow Mule — Bad Bunny",
      "score": 1.4823
    }
  ]
}
```

La réponse complète contient jusqu'à 10 recommandations.

## 8. Tests

Les tests automatisés sont situés dans le répertoire `tests/`.

Pour les exécuter depuis la racine du projet :

```powershell
python -m unittest discover -s tests -v
```

Les tests vérifient notamment :

- Le fonctionnement de la route d'accueil.
- La génération de recommandations avec un profil valide.
- La gestion des chansons reconnues et introuvables.
- Le comportement lorsqu'aucune chanson n'est reconnue.
- La validation d'une liste vide.

L'API a également été testée avec Postman dans le conteneur Docker.

## 9. Limitations

- Les chansons fournies doivent correspondre au catalogue utilisé par le modèle.
- La reconnaissance repose sur le titre et le nom de l'artiste.
- Les recommandations dépendent des habitudes d'écoute présentes dans le jeu de données.
- Le système ne possède pas encore de mécanisme de mise à jour automatique du modèle.
- Les scores de recommandation sont des scores de classement et non des probabilités de préférence.
