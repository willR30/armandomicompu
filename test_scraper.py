

import requests

url = "https://portatiles.com.ni/tienda/"
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
response = requests.get(url, headers=headers)

print(response.text[:2000])  # Imprime los primeros 1000 caracteres del HTML