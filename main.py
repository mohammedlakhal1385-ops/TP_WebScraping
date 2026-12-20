import requests 
from bs4 import BeautifulSoup
from urllib.parse import urljoin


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

    print("2")
    prix = carte.select_one(".price_color").get_text(strip=True)
    disponibilite = carte.select_one(".availability").get_text(" ", strip=True)
    print(prix, disponibilite)

    print("3")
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

    print("4")
    image = carte.select_one("img")
    url_image = urljoin(response.url, image.get("src"))
    texte_alt = image.get("alt", "")
    print(url_image, texte_alt)
    print ("5")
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


    
except requests.exceptions.Timeout:
    print("Délai dépassé.")

except requests.exceptions.HTTPError as e:
    print("Erreur HTTP :", e)

except requests.exceptions.RequestException as e:
    print("Erreur réseau :", e)