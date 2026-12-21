
# ============================================================
# PARTIE 1 : IMPORTATION DES BIBLIOTHEQUES ET CONFIGURATION
# ============================================================

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import time
import csv
import re
import os

# URL du site web à scraper
url = "https://books.toscrape.com/"

# En-têtes HTTP pour identifier notre programme
HEADERS = {
    "User-Agent": "TP-WebScraping-Etudiant/1.0 (usage pedagogique)"
}


try:
    # ============================================================
    # PARTIE 2 : CONNEXION AU SITE ET PREMIERE EXTRACTION
    # ============================================================

    # Envoyer une requête HTTP au site avec un délai maximum de 15 secondes
    response = requests.get(url, headers=HEADERS, timeout=15)

    # Vérifier si la requête a réussi
    response.raise_for_status()

    # Analyser le contenu HTML de la page avec BeautifulSoup
    soup = BeautifulSoup(response.text, "html.parser")

    # Sélectionner la première carte de livre
    carte = soup.select_one("article.product_pod")
    print("Code HTTP :", response.status_code) 
    print("URL finale :", response.url) 
    print("Type de contenu :", response.headers.get("Content-Type")) 
    print("Taille du contenu :", len(response.text)) 

    if carte:

        # Extraire le titre et le lien de la fiche du livre
        lien_titre = carte.select_one("h3 a")
        titre = lien_titre.get("title")
        url_fiche = lien_titre.get("href")

        # Transformer le lien relatif en lien absolu
        url_fiche_absolue = urljoin(response.url, url_fiche)

        print("Titre :", titre)
        print("Lien relatif :", url_fiche)
        print("Lien absolu :", url_fiche_absolue)

        # Extraire le prix et la disponibilité du livre
        print("\nPrix et disponibilité")
        prix = carte.select_one(".price_color").get_text(strip=True)
        disponibilite = carte.select_one(".availability").get_text(" ", strip=True)

        print(prix, disponibilite)

        # Extraire la note du livre à partir de ses classes CSS
        print("\nNote")
        classe_note = carte.select_one("p.star-rating").get("class", [])

        note = next(
            (c for c in classe_note if c != "star-rating"),
            None
        )

        # Associer chaque note textuelle à une valeur numérique
        correspondance_notes = {
            "One": 1,
            "Two": 2,
            "Three": 3,
            "Four": 4,
            "Five": 5
        }

        note_num = correspondance_notes.get(note)

        print("Note :", note)
        print("Note numérique :", note_num)

        # Extraire l'URL de l'image et son texte alternatif
        print("\nImage")
        image = carte.select_one("img")

        url_image = urljoin(response.url, image.get("src"))
        texte_alt = image.get("alt", "")

        print(url_image, texte_alt)

    # ============================================================
    # PARTIE 3 : FONCTION D'EXTRACTION ET AUTOMATISATION
    # DE LA PAGINATION
    # ============================================================

    # Créer une fonction pour extraire les informations d'un livre
    def extraire_livre(carte, page_url):

        # Sélectionner les différents éléments HTML du livre
        titre_el = carte.select_one("h3 a")
        prix_el = carte.select_one(".price_color")
        dispo_el = carte.select_one(".availability")
        note_el = carte.select_one("p.star-rating")
        image_el = carte.select_one("img")

        # Récupérer la classe correspondant à la note
        classes_note = note_el.get("class", []) if note_el else []
        note = next(
            (c for c in classes_note if c != "star-rating"),
            None
        )

        # Retourner les informations extraites sous forme de dictionnaire
        return {
            "titre": titre_el.get("title", "").strip() if titre_el else "",
            "prix": prix_el.get_text(strip=True) if prix_el else "",
            "disponibilite": dispo_el.get_text(" ", strip=True) if dispo_el else "",
            "note": note or "",
            "url_fiche": urljoin(page_url, titre_el.get("href")) if titre_el else "",
            "url_image": urljoin(page_url, image_el.get("src")) if image_el else ""
        }

    # Initialiser la liste qui contiendra tous les livres
    livres = []

    # Extraire les livres présents sur la première page
    for carte in soup.select("article.product_pod"):
        livres.append(extraire_livre(carte, response.url))

    print("\nLivres extraits :", len(livres))

    if livres:
        print(livres[0])

    # Identifier le lien de la page suivante
    print("\nIdentifier la page suivante")

    lien_suivant = soup.select_one("li.next a")

    if lien_suivant:
        url_suivante = urljoin(response.url, lien_suivant.get("href"))
        print(url_suivante)
    else:
        print("Aucune page suivante.")

    # Créer une fonction pour récupérer et analyser une page
    def recuperer_page(url_page):

        reponse = requests.get(url_page, headers=HEADERS, timeout=15)
        reponse.raise_for_status()

        return BeautifulSoup(reponse.text, "html.parser"), reponse.url

    # Initialiser la pagination automatique
    url_courante = "https://books.toscrape.com/"
    tous_les_livres = []
    nb_pages = 0

    # Parcourir toutes les pages jusqu'à l'absence de page suivante
    while url_courante:

        # Récupérer le contenu de la page actuelle
        soup_page, url_finale = recuperer_page(url_courante)
        nb_pages += 1

        # Extraire tous les livres de la page actuelle
        for carte in soup_page.select("article.product_pod"):
            tous_les_livres.append(extraire_livre(carte, url_finale))

        # Rechercher le lien vers la page suivante
        suivant = soup_page.select_one("li.next a")

        # Construire l'URL suivante ou arrêter la pagination
        url_courante = (
            urljoin(url_finale, suivant.get("href"))
            if suivant else None
        )

        # Attendre une seconde avant la prochaine requête
        time.sleep(1)

    print("\nPages parcourues :", nb_pages)
    print("Livres collectés :", len(tous_les_livres))

    # ============================================================
    # PARTIE 4 : NETTOYAGE, ANALYSE ET FILTRAGE DES DONNEES
    # ============================================================

    # Créer une fonction pour convertir le prix en nombre décimal
    def convertir_prix(prix_texte):

        if not isinstance(prix_texte, str):
            return None

        # Rechercher la valeur numérique dans le texte du prix
        correspondance = re.search(r"\d+(?:\.\d+)?", prix_texte)

        if correspondance:
            return float(correspondance.group())

        return None

    # Créer une fonction pour convertir la note en valeur numérique
    def convertir_note(note):

        correspondance_notes = {
            "One": 1,
            "Two": 2,
            "Three": 3,
            "Four": 4,
            "Five": 5
        }

        return correspondance_notes.get(note)

    # Appliquer le nettoyage à tous les livres collectés
    for livre in tous_les_livres:

        livre["prix_num"] = convertir_prix(livre["prix"])
        livre["note_num"] = convertir_note(livre["note"])

    # Afficher un exemple après le nettoyage
    print("\nExemple après nettoyage :")

    if tous_les_livres:
        print(tous_les_livres[0])

    # Afficher le nombre total de livres collectés
    print("\nNombre total de livres :", len(tous_les_livres))

    # Calculer les statistiques des prix valides
    prix_valides = [
        livre["prix_num"]
        for livre in tous_les_livres
        if livre["prix_num"] is not None
    ]

    if prix_valides:
        print("Prix minimum :", min(prix_valides))
        print("Prix maximum :", max(prix_valides))
        print("Prix moyen :", round(sum(prix_valides) / len(prix_valides), 2))
    else:
        print("Aucun prix valide.")

    # Calculer le nombre de livres pour chaque note
    print("\nNombre de livres par note :")

    for note in range(1, 6):

        nombre = sum(
            1 for livre in tous_les_livres
            if livre["note_num"] == note
        )

        print(f"Note {note} : {nombre} livres")

    # Calculer le nombre de livres disponibles et indisponibles
    disponibles = sum(
        1 for livre in tous_les_livres
        if "In stock" in livre["disponibilite"]
    )

    indisponibles = sum(
        1 for livre in tous_les_livres
        if "Out of stock" in livre["disponibilite"]
    )

    print("\nDisponibilité :")
    print("Livres disponibles :", disponibles)
    print("Livres indisponibles :", indisponibles)

    # Filtrer les livres ayant une note supérieure ou égale à 4
    # et un prix inférieur à 30
    print(" FILTRAGE ")

    livres_filtres = []

    for livre in tous_les_livres:

        if livre["note_num"] is not None and livre["prix_num"] is not None:

            if livre["note_num"] >= 4 and livre["prix_num"] < 30:
                livres_filtres.append(livre)

    print("Nombre de livres sélectionnés :", len(livres_filtres))

    # ============================================================
    # PARTIE 5 : EXPORTATION DES RESULTATS DANS DES FICHIERS CSV
    # ============================================================

    # Définir les colonnes à enregistrer dans les fichiers CSV
    champs = [
        "titre",
        "prix",
        "prix_num",
        "disponibilite",
        "note",
        "note_num",
        "url_fiche",
        "url_image"
    ]

    # Exporter les livres filtrés dans un fichier CSV
    with open("high_rated_books.csv", "w", newline="", encoding="utf-8-sig") as fichier:

        writer = csv.DictWriter(
            fichier,
            fieldnames=champs,
            extrasaction="ignore"
        )

        writer.writeheader()
        writer.writerows(livres_filtres)

    print("\nFichier high_rated_books.csv créé.")

    # Créer le dossier data s'il n'existe pas
    os.makedirs("data", exist_ok=True)

    # Exporter tous les livres collectés dans books.csv
    with open("data/books.csv", "w", newline="", encoding="utf-8-sig") as fichier:

        writer = csv.DictWriter(
            fichier,
            fieldnames=champs,
            extrasaction="ignore"
        )

        # Écrire les noms des colonnes puis les données des livres
        writer.writeheader()
        writer.writerows(tous_les_livres)

    print("Export terminé : data/books.csv")


# ============================================================
# GESTION DES ERREURS DE CONNEXION ET DES REQUETES HTTP
# ============================================================

except requests.exceptions.Timeout:
    print("Délai dépassé.")

except requests.exceptions.HTTPError as e:
    print("Erreur HTTP :", e)

except requests.exceptions.RequestException as e:
    print("Erreur réseau :", e)
