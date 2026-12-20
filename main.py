import requests 
from bs4 import BeautifulSoup

url = "https://books.toscrape.com/"
try:
    headers = {"User-Agent": "TP-WebScraping-Etudiant/1.0 (usage pedagogique)"} 
    response = requests.get(url, headers=headers, timeout=15) 
    response.raise_for_status() 
    html = response.text
    soup = BeautifulSoup(response.text, "html.parser")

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