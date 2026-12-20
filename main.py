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


    
except requests.exceptions.Timeout:
    print("Délai dépassé.")

except requests.exceptions.HTTPError as e:
    print("Erreur HTTP :", e)

except requests.exceptions.RequestException as e:
    print("Erreur réseau :", e)