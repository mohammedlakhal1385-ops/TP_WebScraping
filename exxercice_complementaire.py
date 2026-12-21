
# ============================================================
# TP WEB SCRAPING - EXERCICES COMPLEMENTAIRES
# Site : https://books.toscrape.com/
# ============================================================

import requests
import csv
import time
import os
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from datetime import datetime


URL_DEPART = "https://books.toscrape.com/"

HEADERS = {
    "User-Agent": "TP-WebScraping-Etudiant/1.0"
}

os.makedirs("data", exist_ok=True)



def recuperer_page(url):
    reponse = requests.get(
        url,
        headers=HEADERS,
        timeout=15
    )
    reponse.raise_for_status()

    soup = BeautifulSoup(reponse.text, "html.parser")

    return soup, reponse.url


def convertir_prix(prix_texte):
    try:
        valeur = "".join(
            c for c in prix_texte
            if c.isdigit() or c == "."
        )
        return float(valeur) if valeur else None
    except (ValueError, TypeError):
        return None


def convertir_note(note_texte):
    notes = {
        "One": 1,
        "Two": 2,
        "Three": 3,
        "Four": 4,
        "Five": 5
    }

    return notes.get(note_texte)


def extraire_livre(carte, page_url):

    titre_el = carte.select_one("h3 a")
    prix_el = carte.select_one(".price_color")
    dispo_el = carte.select_one(".availability")
    note_el = carte.select_one("p.star-rating")
    image_el = carte.select_one("img")

    classes_note = note_el.get("class", []) if note_el else []

    note = next(
        (classe for classe in classes_note if classe != "star-rating"),
        None
    )

    prix = prix_el.get_text(strip=True) if prix_el else ""

    livre = {
        "titre": titre_el.get("title", "").strip() if titre_el else "",
        "prix": prix,
        "prix_num": convertir_prix(prix),
        "disponibilite": dispo_el.get_text(" ", strip=True) if dispo_el else "",
        "note": note or "",
        "note_num": convertir_note(note),
        "url_fiche": urljoin(page_url, titre_el.get("href")) if titre_el else "",
        "url_image": urljoin(page_url, image_el.get("src")) if image_el else ""
    }

    return livre


def collecter_catalogue(url_depart, max_pages=None):

    url_courante = url_depart
    livres = []
    nb_pages = 0

    while url_courante:

        soup, url_finale = recuperer_page(url_courante)

        nb_pages += 1

        cartes = soup.select("article.product_pod")

        for carte in cartes:
            livre = extraire_livre(carte, url_finale)
            livres.append(livre)

        suivant = soup.select_one("li.next a")

        if suivant and (max_pages is None or nb_pages < max_pages):
            url_courante = urljoin(url_finale, suivant.get("href"))
        else:
            url_courante = None

        print(f"Page {nb_pages} récupérée - {len(livres)} livres")

        if url_courante:
            time.sleep(1)

    return livres, nb_pages


print(" COLLECTE DES DONNEES")

tous_les_livres, nb_pages = collecter_catalogue(URL_DEPART)

print("\nNombre total de livres :", len(tous_les_livres))
print("Nombre total de pages :", nb_pages)


print(" FILTRAGE ")

livres_selectionnes = [
    livre for livre in tous_les_livres
    if livre["note_num"] is not None
    and livre["note_num"] >= 4
    and livre["prix_num"] is not None
    and livre["prix_num"] < 30
]

print("Nombre de livres sélectionnés :", len(livres_selectionnes))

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

with open(
    "data/high_rated_books.csv",
    "w",
    newline="",
    encoding="utf-8-sig"
) as fichier:

    writer = csv.DictWriter(
        fichier,
        fieldnames=champs,
        extrasaction="ignore"
    )

    writer.writeheader()
    writer.writerows(livres_selectionnes)

print("Fichier créé : data/high_rated_books.csv")

print("RECHERCHE")

mot_cle = input("Entrez un mot-clé du titre à rechercher : ").strip().lower()

resultats = [
    livre for livre in tous_les_livres
    if mot_cle in livre["titre"].lower()
]

print("Nombre de résultats :", len(resultats))

for livre in resultats:
    print("\nTitre :", livre["titre"])
    print("Prix :", livre["prix"])
    print("Note :", livre["note_num"])
    print("Lien :", livre["url_fiche"])


print("\n LIMITATION ")

livres_5_pages, pages_5 = collecter_catalogue(
    URL_DEPART,
    max_pages=5
)

print("\nNombre de pages visitées :", pages_5)
print("Nombre de livres collectés :", len(livres_5_pages))




print("RAPPORT ")

prix_valides = [
    livre["prix_num"]
    for livre in tous_les_livres
    if livre["prix_num"] is not None
]

prix_moyen = (
    sum(prix_valides) / len(prix_valides)
    if prix_valides else 0
)

with open(
    "data/report.txt",
    "w",
    encoding="utf-8"
) as fichier:

    fichier.write("===== RAPPORT DE WEBSCRAPING =====\n")
    fichier.write("Site : Books to Scrape\n")
    fichier.write(
        "Date de collecte : "
        + datetime.now().strftime("%d/%m/%Y %H:%M")
        + "\n"
    )

    fichier.write(f"Nombre de pages visitées : {nb_pages}\n")
    fichier.write(f"Nombre total de livres : {len(tous_les_livres)}\n")
    fichier.write(f"Prix moyen : {prix_moyen:.2f} £\n")

    fichier.write("\nRépartition des notes :\n")

    for note in range(1, 6):
        nombre = sum(
            1 for livre in tous_les_livres
            if livre["note_num"] == note
        )

        fichier.write(f"Note {note} : {nombre} livres\n")

print("Rapport créé : data/report.txt")



print("FIND_ALL ET SELECT ")

soup, url_finale = recuperer_page(URL_DEPART)

livres_find_all = soup.find_all(
    "article",
    class_="product_pod"
)


livres_select = soup.select(
    "article.product_pod"
)

print("Avec find_all() :", len(livres_find_all), "livres")
print("Avec select() :", len(livres_select), "livres")

print("\nExemple de titre avec find_all() :")

if livres_find_all:
    titre = livres_find_all[0].find("h3").find("a").get("title")
    print(titre)

print("\nExemple de titre avec select() :")

if livres_select:
    titre = livres_select[0].select_one("h3 a").get("title")
    print(titre)
