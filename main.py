import requests 
url = "https://books.toscrape.com/" 
response = requests.get(url, timeout=15) 
print("Code HTTP :", response.status_code) 
print("URL finale :", response.url) 
print("Type de contenu :", response.headers.get("Content-Type")) 
print("Taille du contenu :", len(response.text)) 

print("\nLes 500 premiers caractères :")
print(response.text[:500])

print("\nType de response.text :", type(response.text))
print("Type de response.content :", type(response.content))

print("\nEncodage :", response.encoding)