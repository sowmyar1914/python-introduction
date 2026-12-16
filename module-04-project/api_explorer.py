"""Module 4 Project — Part 1: API Exploration."""
import argparse
import requests

BASE_URLS = {
    "jsonplaceholder": "https://jsonplaceholder.typicode.com",
    "pokeapi": "https://pokeapi.co/api/v2",
    "restcountries": "https://restcountries.com/v3.1",
}


def call(method, url, summarize, **kwargs):
    """Print the actual transaction and a useful summary, then return JSON."""
    print(f"\n{method} {url}", flush=True)
    try:
        response = requests.request(method, url, timeout=15, **kwargs)
        print("URI:", response.url)
        print(f"Status: {response.status_code} {response.reason}")
        print("Content-Type:", response.headers.get("Content-Type", "Not specified"))
        for name, value in response.headers.items():
            if "ratelimit" in name.lower().replace("-", "") or name.lower() == "retry-after":
                print(f"{name}: {value}")
        # HTTP 4xx/5xx indicate failed requests. Raise an exception to handle them.
        response.raise_for_status()
        data = response.json()
        if isinstance(data, dict) and data.get("success") is False:
            for error in data.get("errors", []):
                print("API reported an error:", error.get("message", "Unknown error"))
            return None
        summarize(data)
        return data
    except requests.HTTPError as error:
        print("HTTP error:", error)
    except requests.RequestException as error:
        print("Request or JSON decoding error:", error)
    except (KeyError, IndexError, TypeError, ValueError, AttributeError) as error:
        print("Unexpected response data:", error)
    return None


def user_list(data):
    print(f"Users returned: {len(data)}")
    for user in data:
        print(f"  {user['name']} — {user['email']}")


def post_summary(data):
    print("Posts returned:", len(data))
    if data:
        print("First title:", data[0]["title"])


def explore_jsonplaceholder():
    print("\n=== API 1: JSONPlaceholder ===")
    base = BASE_URLS["jsonplaceholder"]
    # GET /users is a collection resource. Each member has its own ID.
    call("GET", base + "/users", user_list)
    call("GET", base + "/users/1",
         lambda data: print(f"User: {data['name']} | City: {data['address']['city']}"))
    # Query parameters filter a collection without changing the resource path.
    call("GET", base + "/posts", post_summary, params={"userId": 3})
    # A nested resource expresses the relationship between user 1 and posts.
    call("GET", base + "/users/1/posts", post_summary)
    # POST creates a resource. 201 Created is simulated by JSONPlaceholder.
    call("POST", base + "/posts",
         lambda data: print(f"New post ID: {data['id']} | Title: {data['title']}"),
         json={"title": "Module 4 API project",
               "body": "Learning how REST APIs work.", "userId": 1})


def pokemon_summary(data):
    print(f"Pokemon: {data['name']} | Height: {data['height']/10:.1f} m"
          f" | Weight: {data['weight']/10:.1f} kg")
    print("Abilities:", ", ".join(item["ability"]["name"] for item in data["abilities"]))


def type_summary(data):
    print("Type:", data["name"])
    print("First five:", ", ".join(item["pokemon"]["name"] for item in data["pokemon"][:5]))


def explore_pokeapi():
    print("\n=== API 2: PokeAPI ===")
    base = BASE_URLS["pokeapi"]
    pokemon = call("GET", base + "/pokemon/25/", pokemon_summary)
    # Follow the URL embedded in the JSON rather than reconstructing a related URI.
    # Top-level Pokemon keys include id, name, height, weight, types, abilities,
    # stats, moves, sprites and species; types and abilities contain named URLs.
    if pokemon:
        try:
            type_url = pokemon["types"][0]["type"]["url"]
        except (KeyError, IndexError, TypeError):
            print("Type link unavailable; using the electric type endpoint.")
            type_url = base + "/type/electric/"
    else:
        type_url = base + "/type/electric/"
    call("GET", type_url, type_summary)
    call("GET", base + "/pokemon/",
         lambda data: print("Total records:", data["count"], "| Page:", ", ".join(
             item["name"] for item in data["results"])), params={"limit": 3})
    call("GET", base + "/pokemon/not-a-real-pokemon/", pokemon_summary)


def country_summary(data):
    country = data[0]
    print("Official name:", country["name"]["official"])
    print("Capital:", ", ".join(country.get("capital", [])) or "Not listed")
    print(f"Population: {country['population']:,}")
    print("Region:", country["region"])


def region_summary(data):
    names = sorted(country["name"]["common"] for country in data)
    print("Countries returned:", len(names))
    print("First 10:", ", ".join(names[:10]))


def explore_restcountries():
    print("\n=== API 3: REST Countries ===")
    base = BASE_URLS["restcountries"]
    call("GET", base + "/name/japan", country_summary)
    call("GET", base + "/region/asia", region_summary, params={"fields": "name"})
    # An invalid resource should return an error; the following requests can continue.
    call("GET", base + "/name/not-a-real-country-xyz", country_summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="Run one live call for the presentation")
    args = parser.parse_args()
    if args.demo:
        call("GET", BASE_URLS["jsonplaceholder"] + "/posts", post_summary,
             params={"userId": 3})
    else:
        explore_jsonplaceholder()
        explore_pokeapi()
        explore_restcountries()
    print("\n=== Exploration complete! ===")


if __name__ == "__main__":
    main()
