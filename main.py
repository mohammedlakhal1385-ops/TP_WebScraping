import requests 
from bs4 import BeautifulSoup

url = "https://books.toscrape.com/"
try:
    headers = {"User-Agent": "TP-WebScraping-Etudiant/1.0 (usage pedagogique)"} 
    response = requests.get(url, headers=headers, timeout=15) 
    response.raise_for_status() 
    html = response.text
    soup = BeautifulSoup(response.text, "html.parser")

    print(soup.title)
    print(soup.title.get_text(strip=True))
    print(soup.h1)

except requests.exceptions.Timeout:
    print("Délai dépassé.")

except requests.exceptions.HTTPError as e:
    print("Erreur HTTP :", e)

except requests.exceptions.RequestException as e:
    print("Erreur réseau :", e)