"""Explore GitHub authentication requirements and API key header formats."""

import requests

BASE_URL = "https://api.github.com"


def create_auth_headers(api_key, auth_type):
    """Return headers for the selected authentication pattern."""
    if not isinstance(api_key, str) or not api_key.strip():
        raise ValueError("API key must be a non-empty string.")

    if auth_type == "bearer":
        return {"Authorization": f"Bearer {api_key}"}
    if auth_type == "api-key":
        return {"X-API-Key": api_key}

    raise ValueError("auth_type must be 'bearer' or 'api-key'.")


def main():
    print("AUTH PATTERN RECOGNITION")

    # Disable automatic .netrc authentication for these public tests.
    with requests.Session() as session:
        session.trust_env = False

        for path, expected in [("/user", 401), ("/users/octocat", 200)]:
            url = BASE_URL + path
            print(f"\nGET {url}")
            print("Authentication: None")

            try:
                response = session.get(
                    url,
                    headers={"Accept": "application/vnd.github+json"},
                    timeout=15,
                    allow_redirects=False,
                )
                print(f"Status code: {response.status_code}")
                if response.status_code == expected:
                    print("Result: Authentication required." if expected == 401
                          else "Result: Public user profile accessible.")
                else:
                    print(f"Result: Unexpected status (expected {expected}).")
            except requests.RequestException as error:
                print(f"Request failed: {error}")

    # Use a dummy key to demonstrate both formats safely.
    print("\nHEADER FORMAT EXAMPLES (dummy key)")
    print("Bearer:", create_auth_headers("example-key", "bearer"))
    print("API key:", create_auth_headers("example-key", "api-key"))


if __name__ == "__main__":
    main()
