"""Test API endpoints and report their HTTP status codes."""

import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 10


def status_category(code):
    """Classify an HTTP status code by its range."""
    if 100 <= code < 200:
        return "Informational"
    if 200 <= code < 300:
        return "Success"
    if 300 <= code < 400:
        return "Redirection"
    if 400 <= code < 500:
        return "Client Error"
    if 500 <= code < 600:
        return "Server Error"
    return "Unknown"


def describe_response(response, method):
    """Explain the actual response status in simple terms."""
    code = response.status_code
    if code == 200 and method == "GET":
        return "Request succeeded — resource returned"
    if code == 200 and method == "DELETE":
        return "Request succeeded — deletion acknowledged"

    descriptions = {
        200: "Request succeeded",
        201: "Resource created successfully",
        202: "Request accepted for processing",
        204: "Request succeeded — no response body",
        301: "Resource moved permanently",
        302: "Resource temporarily redirected",
        304: "Resource has not changed",
        400: "Bad request — check the request data",
        401: "Authentication required",
        403: "Access forbidden",
        404: "Resource or endpoint not found",
        405: "HTTP method not allowed",
        429: "Too many requests — rate limit reached",
        500: "Internal server error",
        502: "Bad gateway",
        503: "Service temporarily unavailable",
    }
    return descriptions.get(code, response.reason or "Unknown status")


def diagnose(url, method="GET", data=None):
    """Bonus: make a request to any URL and return a formatted report."""
    method = method.upper()

    # Show the endpoint for JSONPlaceholder, full URL for other APIs.
    target = url
    if url.startswith(BASE_URL + "/"):
        target = url[len(BASE_URL):]

    try:
        response = requests.request(
            method, url, json=data, timeout=TIMEOUT, allow_redirects=False
        )
        code = response.status_code
        category = status_category(code)
        description = describe_response(response, method)
        return (
            f"{method} {target}\n"
            f"  Status: {code} ({category})\n"
            f"  Description: {description}"
        )
    except requests.RequestException as error:
        return (
            f"{method} {target}\n"
            "  Status: N/A (Request Error)\n"
            f"  Description: {error}"
        )


def main():
    new_post = {
        "title": "Status Code Detective",
        "body": "Testing API responses with Python.",
        "userId": 1,
    }

    tests = [
        ("GET", "/posts/1", None),
        ("GET", "/posts/99999", None),
        ("POST", "/posts", new_post),
        ("DELETE", "/posts/1", None),
        ("GET", "/invalidendpoint", None),
        ("GET", "/users/1/todos", None),
    ]

    print("STATUS CODE DETECTIVE\n")
    for method, path, data in tests:
        print(diagnose(BASE_URL + path, method, data))
        print()


if __name__ == "__main__":
    main()
