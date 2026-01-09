import requests
from ariadne import QueryType, MutationType

query = QueryType()
mutation = MutationType()

# AUTH SERVICE DI DOCKER NETWORK
AUTH_URL = "http://auth-service:8000"

@mutation.field("login")
def resolve_login(_, info, username, password):
    response = requests.post(
        f"{AUTH_URL}/login",
        json={
            "username": username,   # ✅ BENAR
            "password": password
        },
        timeout=5
    )

    if response.status_code != 200:
        raise Exception("Login failed")

    data = response.json()

    # SESUAIKAN OUTPUT DENGAN LoginResponse
    return {
        "token": data["token"],
        "role": data["role"]
    }
