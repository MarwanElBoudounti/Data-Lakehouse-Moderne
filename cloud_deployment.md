# Déploiement Cloud pour le dashboard Streamlit

Ce projet est prêt pour un déploiement cloud réel. Le moyen le plus simple et le plus rapide est d'utiliser **Streamlit Community Cloud**.

## Option recommandée : Streamlit Community Cloud

### Étape 1 : Mettre le projet sur GitHub
1. Crée un dépôt GitHub.
2. Copie tout le dossier `code pfa` dans ce dépôt.
3. Assure-toi qu'il contient au moins :
   - `app_streamlit.py`
   - `requirements.txt`
   - `Dockerfile` (optionnel pour d'autres hébergeurs)
   - `data/gold/fact_orders.csv` et `model.pkl` si tu veux qu'ils soient présents dans la version déployée

### Étape 2 : Ouvrir Streamlit Community Cloud
1. Va sur : https://share.streamlit.io/
2. Connecte-toi avec ton compte GitHub.
3. Clique sur "New app".
4. Sélectionne le dépôt GitHub contenant ton projet.
5. Pour la branche, choisis `main` ou celle que tu as utilisée.
6. Pour le chemin du fichier, indique `app_streamlit.py`.
7. Clique sur "Deploy".

### Étape 3 : Vérifier le déploiement
- Une URL publique sera générée automatiquement.
- Ouvre cette URL pour voir ton dashboard en ligne.
- Si l'application ne s'affiche pas, vérifie les logs dans Streamlit Cloud.

### Remarques importantes
- Streamlit Cloud déploie l'application à partir du code du dépôt GitHub.
- Si `data/gold/fact_orders.csv` et `model.pkl` ne sont pas dans le dépôt, le dashboard ne pourra pas charger les données ML.
- Si tu veux un déploiement plus robuste, tu peux stocker les données dans un service cloud ou utiliser une base de données distante.

## Preuve cloud complète du projet
Pour ton projet, la preuve est structurée ainsi :
- `snowflake_pipeline.sql` et `snowflake_snowpark_pipeline.py` montrent la partie Snowflake / Snowpark pour les données.
- `app_streamlit.py` doit être déployé sur Streamlit Community Cloud pour la partie dashboard.

## Autres options de déploiement
Si tu veux aller plus loin, tu peux aussi déployer avec Docker :
- **Render** : service web Docker simple
- **Google Cloud Run** : conteneur cloud serverless
- **Azure App Service** : si tu utilises Azure

## Pour aller plus loin
- Si tu veux, je peux te donner un texte précis à mettre dans ta soutenance ou ton rapport pour expliquer l’architecture cloud :
  - Snowflake pour les données/pipeline
  - Streamlit Cloud pour le dashboard
