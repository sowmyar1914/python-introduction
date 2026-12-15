"""
Exercise: Build Your API Testing Toolkit (Python portion)
Module 4 — REST API Fundamentals
Lesson 10 — Practice Exercise
Estimated time: 40 minutes

Objective: Build a reusable API client class following the base class + subclass pattern.
"""

import requests


# ============================================================
# APIClient base class
# ============================================================
class APIClient:
    """Base class for API clients. Extend this for each specific API."""

    def __init__(self, base_url: str, default_headers: dict = None):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        if default_headers:
            self.session.headers.update(default_headers)

    def _url(self, path: str) -> str:
        """Combine base_url with a path."""
        return f"{self.base_url}/{path.lstrip('/')}"

    def _request(self, method: str, path: str, **kwargs):
        """Send a request and raise an exception for HTTP errors."""
        kwargs.setdefault("timeout", 15)
        response = self.session.request(method, self._url(path), **kwargs)
        response.raise_for_status()
        return response

    def get(self, path: str, **kwargs):
        return self._request("GET", path, **kwargs)

    def post(self, path: str, **kwargs):
        return self._request("POST", path, **kwargs)

    def patch(self, path: str, **kwargs):
        return self._request("PATCH", path, **kwargs)

    def delete(self, path: str, **kwargs):
        return self._request("DELETE", path, **kwargs)


# ============================================================
# JSONPlaceholderClient extending APIClient
# ============================================================
class JSONPlaceholderClient(APIClient):
    """Client for https://jsonplaceholder.typicode.com"""

    def __init__(self):
        super().__init__(
            "https://jsonplaceholder.typicode.com",
            default_headers={"Accept": "application/json"},
        )

    def get_user(self, user_id: int) -> dict:
        """Fetch a single user by ID."""
        return self.get(f"/users/{user_id}").json()

    def get_user_posts(self, user_id: int) -> list:
        """Fetch all posts for a specific user."""
        return self.get("/posts", params={"userId": user_id}).json()

    def create_post(self, user_id: int, title: str, body: str) -> dict:
        """Create a new post (simulated). Returns the created post dict."""
        data = {"userId": user_id, "title": title, "body": body}
        return self.post("/posts", json=data).json()

    def search_posts(self, query: str) -> list:
        """
        Client-side filter: fetch all posts and return those whose title
        contains query (case-insensitive).
        """
        posts = self.get("/posts").json()
        return [
            post for post in posts
            if query.casefold() in post["title"].casefold()
        ]


# ============================================================
# Demo (runs when you execute this file)
# ============================================================
if __name__ == "__main__":
    client = JSONPlaceholderClient()

    try:
        # Get user 5's profile and print name, email, city.
        print("1. User 5 profile:")
        user = client.get_user(5)
        print(f"   Name:  {user['name']}")
        print(f"   Email: {user['email']}")
        print(f"   City:  {user['address']['city']}")

        # Get user 5's posts and print count + first title.
        print("\n2. User 5's posts:")
        posts = client.get_user_posts(5)
        print(f"   Count: {len(posts)}")
        if posts:
            print(f"   First title: {posts[0]['title']}")
        else:
            print("   No posts found.")

        # Create a post and print its id and title.
        print("\n3. Create a new post:")
        created_post = client.create_post(
            5, "My API Toolkit", "Practicing reusable API clients."
        )
        print(f"   ID: {created_post['id']}")
        print(f"   Title: {created_post['title']}")

        # Search posts for keyword "qui" and print count + first 3 titles.
        print("\n4. Search posts for 'qui':")
        matches = client.search_posts("qui")
        print(f"   Matches: {len(matches)}")
        for post in matches[:3]:
            print(f"   - {post['title']}")

    except requests.RequestException as error:
        raise SystemExit(f"API request failed: {error}") from None
    finally:
        client.session.close()
