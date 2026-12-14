"""Inspect three HTTP transactions using JSONPlaceholder."""

import json

import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 15


def print_body(body):
    """Display JSON with indentation, or plain text for other bodies."""
    if not body:
        print("(No body)")
        return

    try:
        print(json.dumps(json.loads(body), indent=2, ensure_ascii=False))
    except (ValueError, TypeError):
        print(body)


def inspect_request(method, path, data=None):
    """Make an HTTP request and display its request and response details."""
    url = BASE_URL + path

    print("\n" + "=" * 70)
    print(f"{method} {path}")
    print("=" * 70)

    try:
        response = requests.request(
            method, url, json=data, timeout=TIMEOUT, allow_redirects=False
        )
    except requests.RequestException as error:
        print(f"Method and URL: {method} {url}")
        print(f"Request failed: {error}")
        return

    # Inspect the prepared request associated with the response.
    request = response.request

    print("\nREQUEST")
    print(f"Method: {request.method}")
    print(f"URL: {request.url}")

    print("\nRequest headers:")
    for name, value in request.headers.items():
        print(f"  {name}: {value}")

    print("\nRequest body:")
    print_body(request.body)

    print("\n" + "-" * 70)
    print("RESPONSE")
    print(f"Status: {response.status_code} {response.reason}")

    print("\nResponse headers:")
    for name, value in response.headers.items():
        print(f"  {name}: {value}")

    # Some servers omit Content-Length, for example with chunked responses.
    for name in ("Content-Type", "Content-Length"):
        if name not in response.headers:
            print(f"  {name}: (Not provided by server)")

    print("\nResponse body:")
    print_body(response.text)

    elapsed_ms = response.elapsed.total_seconds() * 1000
    print(f"\nElapsed time: {elapsed_ms:.2f} ms")


def main():
    print("REQUEST ANATOMY LAB")
    print("Inspecting GET, POST and PATCH transactions.")

    # 1. GET a specific user.
    inspect_request("GET", "/users/1")

    # 2. POST a new post (simulated creation).
    new_post = {
        "title": "My API Anatomy Lab",
        "body": "Practicing API requests with Python.",
        "userId": 1,
    }
    inspect_request("POST", "/posts", new_post)

    # 3. PATCH the title of an existing post (simulated update).
    # Use post 1 because JSONPlaceholder does not persist newly created posts.
    inspect_request("PATCH", "/posts/1", {"title": "Updated API Lab Title"})

    print("\n" + "=" * 70)
    print("Request anatomy lab completed.")


if __name__ == "__main__":
    main()
