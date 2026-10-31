"""
Préparation du nouveau dataset du projet (Jalon 2 - v2)
=======================================================

On abandonne FMA et on utilise des ÉCOUTES RÉELLES d'utilisateurs :
le « Taste Profile » du Million Song Dataset (MSD) — environ 1 million
d'utilisateurs, 384 000 chansons et 48 millions de triplets
(utilisateur, chanson, nombre d'écoutes).

Pour garder notre système actuel (similarité cosinus sur les
caractéristiques audio Spotify) comme modèle de référence, on relie les
chansons du MSD au fichier data/spotify/spotify.csv par (artiste, titre).

Ce script :
  1. télécharge le Taste Profile (fichier HDF5 de 544 Mo, hébergé sur GitHub
     par le projet open source « implicit ») s'il n'est pas déjà présent ;
  2. relie les chansons MSD aux chansons Spotify (artiste + titre normalisés) ;
  3. garde un échantillon de 20 000 utilisateurs (graine fixe) parmi ceux qui
     ont écouté au moins 15 chansons reliées ;
  4. écrit deux fichiers légers, versionnés dans le dépôt :
       - data/msd/ecoutes.csv.gz : user_id, track_id, plays
       - data/msd/chansons.csv   : une ligne par chanson + caractéristiques audio

Le nettoyage (doublons, valeurs extrêmes, filtres) est fait dans le notebook
notebook/jalon2_v2_recommandation.ipynb.

Utilisation (depuis la racine du dépôt) :
    pip install -r requirements.txt
    python scripts/preparer_donnees_msd.py

Source du Taste Profile : http://millionsongdataset.com/tasteprofile/
(Bertin-Mahieux et al., 2011). Fichier HDF5 : github.com/benfred/recommender_data
"""

import os
import re
import unicodedata
import urllib.request

import h5py
import numpy as np
import pandas as pd

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL_MSD = ("https://github.com/benfred/recommender_data/releases/download/"
           "v1.0/msd_taste_profile.hdf5")
FICHIER_MSD = os.path.join(RACINE, "data", "msd", "raw", "msd_taste_profile.hdf5")
FICHIER_SPOTIFY = os.path.join(RACINE, "data", "spotify", "spotify.csv")
SORTIE_ECOUTES = os.path.join(RACINE, "data", "msd", "ecoutes.csv.gz")
SORTIE_CHANSONS = os.path.join(RACINE, "data", "msd", "chansons.csv")

MIN_CHANSONS_PAR_USER = 15   # pour avoir assez d'historique par utilisateur
NB_USERS = 20_000            # taille de l'échantillon (fichier < 10 Mo)
GRAINE = 42

COLONNES_SPOTIFY = [
    "track_id", "artists", "track_name", "album_name", "track_genre",
    "popularity", "duration_ms", "explicit", "danceability", "energy", "key",
    "loudness", "mode", "speechiness", "acousticness", "instrumentalness",
    "liveness", "valence", "tempo", "time_signature",
]


def sans_accents(texte):
    texte = unicodedata.normalize("NFKD", str(texte))
    return texte.encode("ascii", "ignore").decode("ascii")


def normaliser_titre(titre):
    """'Creep (Explicit)' -> 'creep' ; 'Yellow - Live' -> 'yellow'."""
    t = sans_accents(titre).lower()
    t = re.sub(r"\(.*?\)|\[.*?\]", "", t)              # (LP Version), [Remix]
    t = re.split(r" - |feat\.|ft\.|featuring", t)[0]   # - Remastered, feat. X
    t = re.sub(r"[^a-z0-9 ]", "", t)
    return re.sub(r"\s+", " ", t).strip()


def normaliser_artiste(artiste):
    """On garde l'artiste principal : 'Jason Mraz & Colbie Caillat' -> 'jason mraz'."""
    a = sans_accents(artiste).lower()
    a = re.split(r";| feat\.| ft\.| featuring | & | and | x |, ", a)[0]
    a = re.sub(r"^the ", "", a)
    a = re.sub(r"[^a-z0-9 ]", "", a)
    return re.sub(r"\s+", " ", a).strip()


def telecharger_msd():
    if os.path.isfile(FICHIER_MSD):
        return
    os.makedirs(os.path.dirname(FICHIER_MSD), exist_ok=True)
    print("Téléchargement du Taste Profile (544 Mo)...")
    urllib.request.urlretrieve(URL_MSD, FICHIER_MSD)


def main():
    telecharger_msd()

    # --- 1. Chansons du MSD -------------------------------------------------
    f = h5py.File(FICHIER_MSD, "r")
    infos = f["track"][:]                        # song_id, artiste, album, titre
    indptr = f["track_user_plays/indptr"][:]     # matrice creuse chansons x users
    indices = f["track_user_plays/indices"][:]
    plays = f["track_user_plays/data"][:]

    msd = pd.DataFrame({
        "ligne": np.arange(len(infos)),
        "msd_song_id": infos[:, 0].astype(str),
        "msd_artist": [x.decode("utf8", "ignore") for x in infos[:, 1]],
        "msd_title": [x.decode("utf8", "ignore") for x in infos[:, 3]],
    })
    msd["nb_users_msd"] = np.diff(indptr)
    msd["cle_artiste"] = msd["msd_artist"].map(normaliser_artiste)
    msd["cle_titre"] = msd["msd_title"].map(normaliser_titre)
    print("Chansons MSD :", len(msd))

    # --- 2. Chansons Spotify (une seule version par artiste + titre) --------
    spotify = pd.read_csv(FICHIER_SPOTIFY, index_col=0)
    spotify["cle_artiste"] = spotify["artists"].map(normaliser_artiste)
    spotify["cle_titre"] = spotify["track_name"].map(normaliser_titre)
    spotify = (spotify.sort_values("popularity", ascending=False)
               .drop_duplicates(["cle_artiste", "cle_titre"]))
    spotify = spotify[spotify["cle_artiste"].ne("") & spotify["cle_titre"].ne("")]

    lien = msd.merge(spotify[COLONNES_SPOTIFY + ["cle_artiste", "cle_titre"]],
                     on=["cle_artiste", "cle_titre"], how="inner")
    print("Chansons MSD reliées à Spotify :", len(lien),
          "| chansons Spotify distinctes :", lien["track_id"].nunique())

    # --- 3. Écoutes sur les chansons reliées --------------------------------
    morceaux = []
    for ligne, track_id in zip(lien["ligne"], lien["track_id"]):
        debut, fin = indptr[ligne], indptr[ligne + 1]
        morceaux.append(pd.DataFrame({
            "user": indices[debut:fin],
            "track_id": track_id,
            "plays": plays[debut:fin].astype(int),
        }))
    ecoutes = pd.concat(morceaux, ignore_index=True)
    # plusieurs versions MSD d'une même chanson -> on additionne les écoutes
    ecoutes = ecoutes.groupby(["user", "track_id"], as_index=False)["plays"].sum()
    print("Écoutes reliées :", len(ecoutes), "| utilisateurs :", ecoutes["user"].nunique())

    # --- 4. Échantillon d'utilisateurs --------------------------------------
    nb_par_user = ecoutes.groupby("user").size()
    candidats = nb_par_user[nb_par_user >= MIN_CHANSONS_PAR_USER].index.to_numpy()
    rng = np.random.default_rng(GRAINE)
    choisis = np.sort(rng.choice(candidats, size=NB_USERS, replace=False))
    ecoutes = ecoutes[ecoutes["user"].isin(choisis)].copy()

    # identifiants anonymes 0..N-1 à la place des identifiants MSD
    ecoutes["user_id"] = ecoutes["user"].map(
        pd.Series(np.arange(len(choisis)), index=choisis))
    ecoutes = (ecoutes[["user_id", "track_id", "plays"]]
               .sort_values(["user_id", "track_id"]).reset_index(drop=True))

    # --- 5. Table des chansons ----------------------------------------------
    chansons = (lien.sort_values("nb_users_msd", ascending=False)
                .drop_duplicates("track_id"))
    chansons = chansons[chansons["track_id"].isin(ecoutes["track_id"])]
    chansons = chansons[["track_id", "msd_song_id", "msd_artist", "msd_title"]
                        + COLONNES_SPOTIFY[1:]].sort_values("track_id")

    os.makedirs(os.path.dirname(SORTIE_ECOUTES), exist_ok=True)
    ecoutes.to_csv(SORTIE_ECOUTES, index=False, compression="gzip")
    chansons.to_csv(SORTIE_CHANSONS, index=False)
    print(f"OK -> {len(ecoutes)} écoutes, {ecoutes['user_id'].nunique()} utilisateurs, "
          f"{len(chansons)} chansons")


if __name__ == "__main__":
    main()
