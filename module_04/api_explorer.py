"""Explore GET and POST requests with the JSONPlaceholder practice API."""

import json

import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 10


def get_items(path, params=None):
    """Fetch a list and print the request URL, status, and item count."""
    response = requests.get(f"{BASE_URL}{path}", params=params, timeout=TIMEOUT)
    print(f"GET {response.url}")
    print(f"Status code: {response.status_code}")
    response.raise_for_status()
    items = response.json()
    print(f"Items returned: {len(items)}")
    return items


def main():
    print("All users")
    for user in get_items("/users"):
        print(f"- {user['name']} ({user['email']})")

    print("\nPosts by user #3")
    for post in get_items("/posts", params={"userId": 3}):
        print(f"- Post #{post['id']}: {post['title']}")

    print("\nComments on post #1")
    for comment in get_items("/posts/1/comments"):
        print(f"- Comment #{comment['id']}: {comment['name']}")
        print("  " + " ".join(comment["body"].splitlines()))

    print("\nCreate a post (simulated)")
    new_post = {
        "title": "My first API post",
        "body": "I sent this post using Python and requests.",
        "userId": 3,
    }
    response = requests.post(
        f"{BASE_URL}/posts", json=new_post, timeout=TIMEOUT
    )
    print(f"POST {response.url}")
    print(f"Status code: {response.status_code}")
    response.raise_for_status()
    print(json.dumps(response.json(), indent=2))


if __name__ == "__main__":
    try:
        main()
    except requests.RequestException as error:
        raise SystemExit(f"Request failed: {error}") from None
