import requests 
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import time
import csv
from urllib.parse import urlparse


url = "https://books.toscrape.com/"
try:
    headers = {"User-Agent": "TP-WebScraping-Etudiant/1.0 (usage pedagogique)"} 
    response = requests.get(url, headers=headers, timeout=15) 
    response.raise_for_status() 
    soup = BeautifulSoup(response.text, "html.parser")

    carte = soup.select_one("article.product_pod")

    lien_titre = carte.select_one("h3 a")

    titre = lien_titre.get("title")
    url_fiche = lien_titre.get("href")

    url_fiche_absolue = urljoin(response.url, url_fiche)

    print("Titre :", titre)
    print("Lien relatif :", url_fiche)
    print("Lien absolu :", url_fiche_absolue)

    print("Prix et disponibilité")
    prix = carte.select_one(".price_color").get_text(strip=True)
    disponibilite = carte.select_one(".availability").get_text(" ", strip=True)
    print(prix, disponibilite)

    print("Note")
    classe_note = carte.select_one("p.star-rating").get("class", [])

    note = next(
        (c for c in classe_note if c != "star-rating"),
        None
    )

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

    print("Image")
    image = carte.select_one("img")
    url_image = urljoin(response.url, image.get("src"))
    texte_alt = image.get("alt", "")
    print(url_image, texte_alt)
    print ("Construire une fonction d’extraction")
    def extraire_livre(carte, page_url):
        titre_el = carte.select_one("h3 a")
        prix_el = carte.select_one(".price_color")
        dispo_el = carte.select_one(".availability")
        note_el = carte.select_one("p.star-rating")
        image_el = carte.select_one("img")
        classes_note = note_el.get("class", []) if note_el else []
        note = next((c for c in classes_note if c != "star-rating"), None)
        return {
       "titre": titre_el.get("title", "").strip() if titre_el else "",
       "prix": prix_el.get_text(strip=True) if prix_el else "",
       "disponibilite": dispo_el.get_text(" ", strip=True) if dispo_el else "",
       "note": note or "",
       "url_fiche": urljoin(page_url, titre_el.get("href")) if titre_el else "",
       "url_image": urljoin(page_url, image_el.get("src")) if image_el else ""
    }


    livres = []

    for carte in soup.select("article.product_pod"):
        livres.append(extraire_livre(carte, response.url))

    print("Livres extraits :", len(livres))
    print(livres[0])

    print("Identifier la page suivante")

    lien_suivant = soup.select_one("li.next a")
    if lien_suivant:
        url_suivante = urljoin(response.url, lien_suivant.get("href"))
        print(url_suivante)
    else:
        print("Aucune page suivante.") 

    print ("Automatiser la pagination")
    HEADERS = {"User-Agent": "TP-WebScraping-Etudiant/1.0"}
    def recuperer_page(url):
        reponse = requests.get(url, headers=HEADERS, timeout=15)
        reponse.raise_for_status()
        return BeautifulSoup(reponse.text, "html.parser"), reponse.url
    url_courante = "https://books.toscrape.com/"
    tous_les_livres = []
    nb_pages = 0
    while url_courante :
        soup_page, url_finale = recuperer_page(url_courante)
        nb_pages += 1
        for carte in soup_page.select("article.product_pod"):
            tous_les_livres.append(extraire_livre(carte, url_finale))
        suivant = soup_page.select_one("li.next a")
        url_courante = urljoin(url_finale, suivant.get("href")) if suivant else None
        time.sleep(1)
    
    print("Pages parcourues :", nb_pages)
    print("Livres collectés :", len(tous_les_livres))

    print ("Nettoyage du prix")
    import re
    def convertir_prix(prix_texte):
        if not isinstance(prix_texte, str):
            return None

        correspondance = re.search(r"\d+(?:\.\d+)?", prix_texte)

        if correspondance:
             return float(correspondance.group())

        return None
    print("Conversion de la note ")
    def convertir_note(note):
        correspondance_notes = {
        "One": 1,
        "Two": 2,
        "Three": 3,
        "Four": 4,
        "Five": 5
    }

        return correspondance_notes.get(note)
    print("Nettoyage des données")

    for livre in tous_les_livres:
        livre["prix_num"] = convertir_prix(livre["prix"])
        livre["note_num"] = convertir_note(livre["note"])
    

    print("Exemple après nettoyage :")
    print(tous_les_livres[0])


    print("Nombre total de livres :", len(tous_les_livres))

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
    print("\nNombre de livres par note :")

    for note in range(1, 6):
        nombre = sum(
            1 for livre in tous_les_livres
            if livre["note_num"] == note
        )
        print(f"Note {note} : {nombre} livres")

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


    print("\n===== EXERCICE 1 : FILTRAGE =====")

    livres_filtres = []

    for livre in tous_les_livres:

        if livre["note_num"] is not None and livre["prix_num"] is not None:

            if livre["note_num"] >= 4 and livre["prix_num"] < 30:
                 livres_filtres.append(livre)

    print("Nombre de livres sélectionnés :", len(livres_filtres))

# Exporter les livres filtrés
    with open("high_rated_books.csv", "w", newline="", encoding="utf-8-sig") as fichier:

        writer = csv.DictWriter(
            fichier,
            fieldnames=champs,
            extrasaction="ignore"
        )

        writer.writeheader()
        writer.writerows(livres_filtres)

    print("Fichier high_rated_books.csv créé.")


    import csv
    import os
    os.makedirs("data", exist_ok=True)
    champs = ["titre", "prix", "prix_num", "disponibilite",
      "note", "note_num", "url_fiche", "url_image"]
    with open("data/books.csv", "w", newline="", encoding="utf-8-sig") as fichier:
     writer = csv.DictWriter(fichier, fieldnames=champs, extrasaction="ignore")
     writer.writeheader()
     writer.writerows(tous_les_livres)
    print("Export terminé : data/books.csv")
    




    
except requests.exceptions.Timeout:
    print("Délai dépassé.")

except requests.exceptions.HTTPError as e:
    print("Erreur HTTP :", e)

except requests.exceptions.RequestException as e:
    print("Erreur réseau :", e)