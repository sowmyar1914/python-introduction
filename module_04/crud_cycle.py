"""Demonstrate a complete CRUD request cycle with JSONPlaceholder."""

import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 10


def send_request(step, method, path, **kwargs):
    """Send a request and display its real HTTP status."""
    url = BASE_URL + path
    print(f"\n{step}")
    print(f"{method} {url}")
    response = requests.request(method, url, timeout=TIMEOUT, **kwargs)
    print(f"Status code: {response.status_code}")
    return response


def main():
    # 1. CREATE
    new_todo = {
        "userId": 1,
        "title": "Complete Module 4",
        "completed": False,
    }
    response = send_request("1. CREATE", "POST", "/todos", json=new_todo)
    response.raise_for_status()
    created_todo = response.json()
    todo_id = created_todo["id"]
    todo_path = f"/todos/{todo_id}"
    print("Creation response:", created_todo)
    print(f"Received todo ID: {todo_id} (simulated creation).")

    # 2. READ using the ID returned by POST
    response = send_request("2. READ", "GET", todo_path)
    if response.status_code == 404:
        print("Todo not found. JSONPlaceholder does not persist new todos.")
    elif response.ok:
        print("Todo retrieved:", response.json())
    else:
        print("Read failed:", response.reason)

    # 3. UPDATE
    response = send_request(
        "3. UPDATE", "PATCH", todo_path, json={"completed": True}
    )
    if response.ok:
        print("Update response:", response.json())
        print("The server returned a simulated update response.")
    else:
        print("Update failed:", response.reason)
        print("The simulated todo ID may not exist on the server.")

    # 4. READ AGAIN
    response = send_request("4. READ AGAIN", "GET", todo_path)
    if response.status_code == 404:
        print("Cannot verify the update because the todo was not persisted.")
    elif response.ok:
        todo = response.json()
        print("Todo retrieved:", todo)
        if todo.get("completed") is True:
            print("The retrieved todo is marked as completed.")
        else:
            print("The retrieved todo is not marked as completed.")
    else:
        print("Verification failed:", response.reason)

    # 5. DELETE
    response = send_request("5. DELETE", "DELETE", todo_path)
    if response.ok:
        print("The server acknowledged the simulated deletion.")
    else:
        print("Delete failed:", response.reason)

    # 6. VERIFY
    response = send_request("6. VERIFY", "GET", todo_path)
    if response.status_code == 404:
        print("Todo not found (404). Simulated writes do not persist,")
        print("so this response alone cannot prove deletion.")
    elif response.ok:
        print("Todo is still accessible:", response.json())
    else:
        print("Verification failed:", response.reason)

    print("\nAll six CRUD requests completed.")


if __name__ == "__main__":
    try:
        main()
    except requests.RequestException as error:
        raise SystemExit(f"Request failed: {error}") from None
