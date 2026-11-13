# AGENTS.md — Projet IA : Système de recommandation musicale

## Contexte
Projet étudiant en intelligence artificielle réalisé dans le cadre du cours IFM31111. L'objectif est de développer un système de recommandation musicale à partir des habitudes d'écoute des utilisateurs.

## Technologies
- Python
- Jupyter Notebook
- Pandas et NumPy
- Scikit-learn
- MLflow
- Git et GitHub

## Modèles utilisés
- Baseline basée sur la popularité
- KNN User-User
- KNN Item-Item
- SVD avec TruncatedSVD

## Évaluation
- Precision@10
- Recall@10
- Comparaison des modèles sur un même groupe d'utilisateurs.
- Séparation stricte entre utilisateurs d'optimisation et utilisateurs d'évaluation finale.

## Règles de travail
1. Préserver autant que possible la structure et le style du notebook existant.
2. Ne pas réécrire inutilement le projet.
3. Ne jamais inventer de résultats, de métriques ou de données.
4. Utiliser MLflow pour assurer la traçabilité des expériences.
5. Éviter les modifications inutiles aux données originales.
6. Ne pas modifier directement la base `mlflow.db` sans nécessité explicite.
7. Ne pas lancer automatiquement toutes les cellules du notebook.
8. Expliquer les modifications effectuées et identifier les cellules concernées.
9. Privilégier les solutions simples et adaptées au niveau d'un projet étudiant.
10. Signaler les problèmes méthodologiques plutôt que de les masquer.

## Priorité
L'objectif est de terminer un projet fonctionnel, cohérent et reproductible pour le Jalon 2. Éviter d'ajouter de nouveaux modèles ou fonctionnalités qui ne sont pas nécessaires aux exigences du cours.