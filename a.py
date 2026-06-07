import requests

url = "https://dragonball-api.com/api/characters"

respuesta = requests.get(url, timeout=5)

data = respuesta.json()

personajes = data['items']

print(personajes)