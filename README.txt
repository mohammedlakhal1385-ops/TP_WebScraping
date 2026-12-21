README – TP Web Scraping avec Requests et BeautifulSoup

1. DESCRIPTION DU PROJET

Ce projet consiste à réaliser un Web Scraping du site https://books.toscrape.com/ afin de collecter automatiquement les informations des livres : titre, prix, disponibilité, note et URL de l'image.

Les données sont ensuite nettoyées, analysées et exportées dans des fichiers CSV.

2. VERSION DE PYTHON

Python 3.10 ou version supérieure.

Pour vérifier la version installée, exécuter la commande :
python --version

3. DEPENDANCES

Les bibliothèques utilisées dans ce projet sont :

- requests : pour envoyer des requêtes HTTP et récupérer les pages web.
- beautifulsoup4 : pour analyser le contenu HTML et extraire les informations.
- csv : pour exporter les données dans des fichiers CSV.
- urllib : pour construire les URL absolues.
- time : pour gérer les pauses entre les requêtes.
- re : pour le nettoyage des données.
- os : pour créer le dossier de stockage.

Installation des dépendances :

pip install requests beautifulsoup4

4. STRUCTURE DU PROJET

TP_Requests_BeautifulSoup/
│
├── main.py
├── high_rated_books.csv
├── README.txt
│
└── data/
    └── books.csv

5. COMMANDE D'EXECUTION

Ouvrir le terminal dans le dossier du projet et exécuter :

python main.py

6. RESULTATS GENERES

Après l'exécution du programme, deux fichiers CSV sont générés :

- data/books.csv : contient tous les livres collectés et leurs informations nettoyées.
- high_rated_books.csv : contient les livres ayant une note supérieure ou égale à 4 et un prix inférieur à 30.

Les fichiers CSV peuvent être ouverts avec Microsoft Excel pour consulter les résultats.