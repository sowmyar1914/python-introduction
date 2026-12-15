"""Compare API response headers and demonstrate a custom request header."""

import json

import requests

STUDENT_NAME = "Sowmya Ragi"
TIMEOUT = 15
ENDPOINTS = [
    "https://jsonplaceholder.typicode.com/posts/1",
    "https://jsonplaceholder.typicode.com/users/1",
    "https://httpbin.org/get",
]
CACHE_HEADERS = {
    "cache-control", "expires", "etag", "last-modified", "age",
    "vary", "pragma", "cache-status", "cf-cache-status", "x-cache",
}


def inspect_headers(url):
    """Send a GET request and report relevant response headers."""
    print("\n" + "=" * 70)
    print(f"GET {url}")

    try:
        response = requests.get(url, timeout=TIMEOUT)
        headers = response.headers
        print(f"Status: {response.status_code} {response.reason}")
        print("Content-Type:", headers.get("Content-Type", "Not specified"))
        print("Content-Length:", headers.get("Content-Length", "Not specified"))

        caching = {
            name: value for name, value in headers.items()
            if name.lower() in CACHE_HEADERS
        }
        print("Caching headers present:", "Yes" if caching else "No")
        for name, value in caching.items():
            print(f"  {name}: {value}")

        rate_limits = {
            name: value for name, value in headers.items()
            if "ratelimit" in name.lower().replace("-", "")
            or name.lower() == "retry-after"
        }
        print("Rate-limiting headers:")
        if rate_limits:
            for name, value in rate_limits.items():
                print(f"  {name}: {value}")
        else:
            print("  None found")

        print("Total response headers:", len(headers))

    except requests.RequestException as error:
        print("Request failed:", error)


def send_custom_headers():
    """Send JSON and verify the student-name header echoed by httpbin."""
    url = "https://httpbin.org/post"
    custom_headers = {"X-Student-Name": STUDENT_NAME}
    payload = {
        "assignment": "Header Inspector",
        "message": "Testing custom HTTP headers",
    }

    print("\n" + "=" * 70)
    print(f"POST {url}")
    print("Custom header sent:", custom_headers)
    print("JSON body sent:", json.dumps(payload))

    try:
        response = requests.post(
            url, json=payload, headers=custom_headers, timeout=TIMEOUT
        )
        print(f"Status: {response.status_code} {response.reason}")
        print("Response:")

        try:
            echoed = response.json()
        except ValueError:
            print(response.text)
            print("Verification unavailable: response is not JSON.")
            return

        print(json.dumps(echoed, indent=2))
        if not response.ok:
            print("Verification unavailable: POST was unsuccessful.")
            return

        # HTTP header names are case-insensitive.
        echoed_headers = {
            name.lower(): value
            for name, value in echoed.get("headers", {}).items()
        }
        if echoed_headers.get("x-student-name") == STUDENT_NAME:
            print("Verification: Custom student-name header received.")
        else:
            print("Verification: Custom student-name header was not echoed.")

        print("JSON body matches:", echoed.get("json") == payload)

    except requests.RequestException as error:
        print("Request failed:", error)


def main():
    print("HEADER INSPECTOR")
    for endpoint in ENDPOINTS:
        inspect_headers(endpoint)
    send_custom_headers()
    print("\n" + "=" * 70)
    print("Header inspection complete.")


if __name__ == "__main__":
    main()
