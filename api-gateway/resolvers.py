import requests
from ariadne import QueryType, MutationType

query = QueryType()
mutation = MutationType()

AUTH_URL = "http://auth-service:8000"


# =====================
# QUERIES
# =====================
@query.field("users")
def resolve_users(_, info):
    response = requests.get(f"{AUTH_URL}/users", timeout=5)
    
    if response.status_code != 200:
        raise Exception("Failed to fetch users")
    
    return response.json()


# =====================
# MUTATIONS
# =====================
@mutation.field("login")
def resolve_login(_, info, username, password):
    response = requests.post(
        f"{AUTH_URL}/login",
        json={
            "username": username,
            "password": password
        },
        timeout=5
    )

    if response.status_code != 200:
        error_data = response.json()
        raise Exception(error_data.get("error", "Login failed"))

    data = response.json()

    return {
        "token": data["token"],
        "role": data["role"],
        "username": data["username"]
    }


@mutation.field("register")
def resolve_register(_, info, username, password, role):
    response = requests.post(
        f"{AUTH_URL}/register",
        json={
            "username": username,
            "password": password,
            "role": role
        },
        timeout=5
    )

    if response.status_code != 201:
        error_data = response.json()
        raise Exception(error_data.get("error", "Registration failed"))

    data = response.json()

    return {
        "id": data["id"],
        "username": data["username"],
        "role": data["role"]
    }


@mutation.field("deleteUser")
def resolve_delete_user(_, info, id):
    response = requests.delete(f"{AUTH_URL}/users/{id}", timeout=5)
    
    if response.status_code != 200:
        error_data = response.json()
        raise Exception(error_data.get("error", "Delete failed"))
    
    return {"message": "User deleted successfully"}