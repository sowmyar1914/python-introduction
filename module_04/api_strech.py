import requests

BASE_URL = "https://pokeapi.co/api/v2/"

experiments = [
    ("Root resources", "", None),
    ("First page", "pokemon", {"limit": 3, "offset": 0}),
    ("Second page", "pokemon", {"limit": 3, "offset": 3}),
    ("By ID", "pokemon/25/", None),
    ("By name", "pokemon/pikachu/", None),
    ("Name query experiment", "pokemon", {"limit": 3, "name": "pikachu"}),
    ("Electric type", "type/electric/", None),
    ("Invalid name", "pokemon/not-a-real-pokemon/", None),
]

for label, path, params in experiments:
    print(f"\n{label}")
    try:
        response = requests.get(BASE_URL + path, params=params, timeout=15)
        print("URL:", response.url)
        print("Status code:", response.status_code)

        if response.status_code != 200:
            print("Error:", response.text[:200])
            continue

        data = response.json()
        if path == "":
            print("Resources:", ", ".join(data))
        elif "results" in data:
            print("Total records:", data["count"])
            print("Page size:", len(data["results"]))
            print("Names:", [item["name"] for item in data["results"]])
            print("Next page:", data["next"])
        elif path.startswith("type/"):
            print("Type:", data["name"])
            print("Pokémon count:", len(data["pokemon"]))
        else:
            print("ID:", data["id"])
            print("Name:", data["name"])
            print("Types:", [item["type"]["name"] for item in data["types"]])
    except requests.RequestException as error:
        print("Request failed:", error)