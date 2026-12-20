import requests 
from bs4 import BeautifulSoup

url = "https://books.toscrape.com/"
try:
    headers = {"User-Agent": "TP-WebScraping-Etudiant/1.0 (usage pedagogique)"} 
    response = requests.get(url, headers=headers, timeout=15) 
    response.raise_for_status() 
    soup = BeautifulSoup(response.text, "html.parser")

    print(soup.title)
    print(soup.title.get_text(strip=True))
    print(soup.h1)

    print("2")

    premier_lien = soup.select_one("h3 a")
    tous_les_liens = soup.select("h3 a")
    if premier_lien:
        print(premier_lien.get_text(strip=True))
        print(premier_lien.get("href"))

    print("3")
    
    premier_article = soup.find("article") 
    articles = soup.find_all("article") 
    print("Nombre de cartes :", len(articles)) 
    print(articles[0].prettify()) 
except requests.exceptions.Timeout:
    print("Délai dépassé.")

except requests.exceptions.HTTPError as e:
    print("Erreur HTTP :", e)

except requests.exceptions.RequestException as e:
    print("Erreur réseau :", e)