import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE_URL = "https://prueba-data-lead-pqhwvrn6bq-uc.a.run.app"

url = urljoin(BASE_URL, "/registro/1")

response = requests.get(url, timeout=20)

soup = BeautifulSoup(response.text, "html.parser")

# Extraer información del producto
tabla = soup.find("table", id="ficha")

print("DATOS DEL PRODUCTO")

for fila in tabla.find_all("tr"):
    campo = fila.find("th").get_text(strip=True)
    valor = fila.find("td").get_text(strip=True)

    print(f"{campo}: {valor}")


# Identificar el siguiente registro
siguiente = soup.find("a", rel="next")

if siguiente:
    siguiente_url = urljoin(BASE_URL, siguiente["href"])
    print("\nSIGUIENTE REGISTRO:")
    print(siguiente_url)
else:
    print("\nNo existe un siguiente registro.")