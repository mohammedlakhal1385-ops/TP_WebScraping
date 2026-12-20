import requests 
url = "https://books.toscrape.com/"
try:
    headers = {"User-Agent": "TP-WebScraping-Etudiant/1.0 (usage pedagogique)"} 
    response = requests.get(url, headers=headers, timeout=15) 
    response.raise_for_status() 
    html = response.text
    print(response.headers)

    print("Content-Type :", response.headers.get("Content-Type"))
    print("Content-Length :", response.headers.get("Content-Length"))
    print("Last-Modified :", response.headers.get("Last-Modified"))

except requests.exceptions.Timeout:
    print("Délai dépassé.")

except requests.exceptions.HTTPError as e:
    print("Erreur HTTP :", e)

except requests.exceptions.RequestException as e:
    print("Erreur réseau :", e)