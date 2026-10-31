# projet-musical-IA

Système de recommandation musicale personnalisé — projet IA à La Cité (Groupe 9 : Jacob Beaudry et Salomé Bolivar).

À partir des chansons qu'un utilisateur aime, le système propose un **Top 5** de chansons à découvrir. Les métriques suivies sont celles du *Contrat d'optimisation* : précision@5, rappel@5, hit rate@5 (indicateur de satisfaction) et temps d'inférence.

## Contenu du dépôt

| Chemin | Contenu |
|---|---|
| `notebook/jalon1.ipynb` | Exploration initiale (dataset FMA) |
| `notebook/jalon2.ipynb` | Jalon 2, version 1 : nettoyage FMA, classification de genre (KNN, SVM, arbre), premières recommandations par similarité cosinus sur `spotify.csv` |
| `notebook/jalon2_v2_recommandation.ipynb` | **Jalon 2, version 2** : nouveau dataset avec des écoutes réelles, nouveaux modèles de filtrage collaboratif (KNN item-item, SVD, EASE) comparés au système cosinus |
| `scripts/preparer_donnees_msd.py` | Crée `data/msd/` à partir du Taste Profile du Million Song Dataset |
| `data/spotify/spotify.csv` | 114 000 chansons Spotify avec leurs caractéristiques audio |
| `data/msd/ecoutes.csv.gz` | Échantillon de 20 000 utilisateurs : `user_id`, `track_id`, `plays` (nombre d'écoutes) |
| `data/msd/chansons.csv` | Les chansons de l'échantillon, avec leurs infos et caractéristiques Spotify |

## Résultats du Jalon 2 v2 (jeu de test, 2 000 nouveaux utilisateurs)

| Modèle | Précision@5 | Rappel@5 | Hit rate@5 |
|---|---|---|---|
| Cosinus audio (système actuel, référence) | 1,2 % | 1,3 % | 5,8 % |
| Popularité | 6,4 % | 5,5 % | 21,2 % |
| SVD (k = 32) | 11,0 % | 11,1 % | 38,7 % |
| KNN item-item | 14,9 % | 15,3 % | 46,8 % |
| **EASE (λ = 10)** | **19,1 %** | **20,0 %** | **56,9 %** |

Temps d'inférence : moins de 1 ms par utilisateur pour tous les modèles (cible du contrat : moins de 5 s).

## Lancer le projet

```bash
pip install -r requirements.txt
jupyter notebook notebook/jalon2_v2_recommandation.ipynb
```

Les fichiers de `data/msd/` sont déjà dans le dépôt. Pour les recréer (télécharge un fichier de 544 Mo, ignoré par git) :

```bash
python scripts/preparer_donnees_msd.py
```

## Sources des données

- Spotify Tracks Dataset (Kaggle) : `data/spotify/spotify.csv`
- Million Song Dataset, *Taste Profile Subset* — Bertin-Mahieux et al., 2011 : <http://millionsongdataset.com/tasteprofile/>. Copie HDF5 utilisée par le script : <https://github.com/benfred/recommender_data>
