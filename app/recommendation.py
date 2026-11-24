
import re
import numpy as np
from scipy.sparse import csr_matrix


def generer_recommandations(artefact, profil_utilisateur, nombre=10):

    # Valider les données reçues
    if not isinstance(profil_utilisateur, list) or not profil_utilisateur:
        raise ValueError("Le profil doit contenir une liste de chansons non vide.")

    if not all(isinstance(chanson, str) for chanson in profil_utilisateur):
        raise ValueError("Chaque chanson doit être représentée par du texte.")

    if not isinstance(nombre, int) or isinstance(nombre, bool) or nombre < 1:
        raise ValueError("Le nombre de recommandations doit être supérieur à zéro.")

    # Récupérer les données du modèle
    knn = artefact["modele"]
    song_names = artefact["song_names"]
    user_ids = artefact["user_ids"]
    chansons_par_utilisateur = artefact["chansons_par_utilisateur"]

    # Trouver les chansons du profil dans le catalogue
    chansons_disponibles = []
    chansons_introuvables = []

    for chanson in profil_utilisateur:

        if " — " not in chanson:
            chansons_introuvables.append(chanson)
            continue

        titre, artiste = chanson.split(" — ", 1)

        correspondances = [
            nom for nom in song_names
            if titre.strip().lower() == str(nom).split(" — ")[0].strip().lower()
            and artiste.strip().lower() == str(nom).split(" — ")[-1].strip().lower()
        ]

        if correspondances:
            nom_trouve = correspondances[0]

            if nom_trouve not in chansons_disponibles:
                chansons_disponibles.append(nom_trouve)
        else:
            chansons_introuvables.append(chanson)

    # Vérifier qu'au moins une chanson est reconnue
    if not chansons_disponibles:
        raise ValueError("Aucune chanson du profil n'a été reconnue.")

    # Créer le vecteur du profil
    indices_chansons = [
        song_names.get_loc(chanson)
        for chanson in chansons_disponibles
    ]

    profil_vector = csr_matrix(
        (
            np.full(len(indices_chansons), np.log1p(1)),
            (np.zeros(len(indices_chansons)), indices_chansons)
        ),
        shape=(1, len(song_names))
    )

    # Trouver les utilisateurs similaires
    nombre_voisins = min(artefact["k"], artefact["matrice"].shape[0])

    distances, indices = knn.kneighbors(
        profil_vector,
        n_neighbors=nombre_voisins
    )

    utilisateurs_similaires = []

    for distance, index in zip(distances[0], indices[0]):
        utilisateurs_similaires.append({
            "user_id": user_ids[index],
            "similarite": 1 - distance
        })

    # Générer les recommandations
    scores_recommandations = {}

    for utilisateur in utilisateurs_similaires:
        user_id = utilisateur["user_id"]
        similarite = utilisateur["similarite"]

        chansons_voisin = chansons_par_utilisateur[user_id]

        for chanson, playcount in chansons_voisin.items():

            # Ignorer les chansons déjà présentes dans le profil
            if chanson in chansons_disponibles:
                continue

            score = similarite * np.log1p(playcount)

            scores_recommandations[chanson] = (
                scores_recommandations.get(chanson, 0) + score
            )

    # Trier les recommandations par score
    recommandations_triees = sorted(
        scores_recommandations.items(),
        key=lambda x: x[1],
        reverse=True
    )

    # Limiter à 2 chansons par artiste
    recommandations_finales = []
    artistes_comptes = {}

    for chanson, score in recommandations_triees:
        artiste = re.split(r"\s+[-–—]\s+", chanson)[-1].strip()

        if artistes_comptes.get(artiste, 0) < 2:
            recommandations_finales.append((chanson, score))
            artistes_comptes[artiste] = artistes_comptes.get(artiste, 0) + 1

        if len(recommandations_finales) == nombre:
            break

    return {
        "recommandations": recommandations_finales,
        "chansons_reconnues": chansons_disponibles,
        "chansons_introuvables": chansons_introuvables
    }
