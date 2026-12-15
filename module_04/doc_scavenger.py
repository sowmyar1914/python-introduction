"""Find the three most-starred public repositories in Google's GitHub organization."""

import requests

URL = "https://api.github.com/search/repositories"


def main():
    params = {
        "q": "org:google",
        "sort": "stars",
        "order": "desc",
        "per_page": 3,
    }
    headers = {"Accept": "application/vnd.github+json"}

    print("TOP 3 GOOGLE REPOSITORIES BY STARS")
    print("=" * 55)

    try:
        # Disable automatic netrc authentication for the public API exercise.
        with requests.Session() as session:
            session.trust_env = False
            response = session.get(
                URL, params=params, headers=headers, timeout=15
            )

        print("Request URL:", response.url)
        print("Status code:", response.status_code)

        if response.ok:
            data = response.json()
            repositories = data["items"]

            if data.get("incomplete_results"):
                print("GitHub reported that the search results may be incomplete.")

            if not repositories:
                print("No matching repositories found.")

            for rank, repo in enumerate(repositories, start=1):
                print(f"\n{rank}. {repo['full_name']}")
                print("   Description:", repo.get("description") or "Not specified")
                print(f"   Stars: {repo['stargazers_count']:,}")
                print("   Primary language:", repo.get("language") or "Not specified")
        else:
            print("Search failed:", response.reason)
            print(response.text)

        remaining = response.headers.get("X-RateLimit-Remaining", "Not specified")
        limit = response.headers.get("X-RateLimit-Limit", "Not specified")
        print("\n" + "=" * 55)
        print("Remaining rate limit:", remaining)
        print("Total rate limit:", limit)

    except requests.RequestException as error:
        print("Request failed:", error)


if __name__ == "__main__":
    main()
