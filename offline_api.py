""REST API examples for assessment by inspection ONLY. Never called by the GUI."""
import requests

BASE_URL = "https://example.invalid"
TOKEN = "YOUR_TOKEN_HERE"
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}
TIMEOUT = 10


def get_learner(learner_id):
    try:
        response = requests.get(f"{BASE_URL}/api/learner/{learner_id}",
                                headers=HEADERS, timeout=TIMEOUT)
        if response.status_code == 200:
            return response.json()
        response.raise_for_status()
    except requests.RequestException as error:
        print(f"GET learner failed: {error}")
    return None


def post_learner(data):
    try:
        response = requests.post(f"{BASE_URL}/api/learner", json=data,
                                 headers=HEADERS, timeout=TIMEOUT)
        if response.status_code == 201:
            return response.json()
        response.raise_for_status()
    except requests.RequestException as error:
        print(f"POST learner failed: {error}")
    return None


def put_learner(learner_id, data):
    try:
        response = requests.put(f"{BASE_URL}/api/learner/{learner_id}", json=data,
                                headers=HEADERS, timeout=TIMEOUT)
        if response.status_code in (200, 204):
            return True
        response.raise_for_status()
    except requests.RequestException as error:
        print(f"PUT learner failed: {error}")
    return False


def delete_learner(learner_id):
    try:
        response = requests.delete(f"{BASE_URL}/api/learner/{learner_id}",
                                   headers=HEADERS, timeout=TIMEOUT)
        if response.status_code in (200, 204):
            return True
        response.raise_for_status()
    except requests.RequestException as error:
        print(f"DELETE learner failed: {error}")
    return False
