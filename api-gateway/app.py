from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os
from ariadne import load_schema_from_path, make_executable_schema, graphql_sync
from resolvers import query, mutation

type_defs = load_schema_from_path("schema.graphql")
schema = make_executable_schema(type_defs, query, mutation)

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True)

AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://auth-service:8000")
MEDICAL_SERVICE_URL = os.getenv("MEDICAL_SERVICE_URL", "http://medical-record-service:8000")

def forward_auth_header():
    auth_header = request.headers.get("Authorization")
    if auth_header:
        return {"Authorization": auth_header}
    return {}

@app.route("/patients", methods=["GET", "POST", "OPTIONS"])
def proxy_patients():
    if request.method == "OPTIONS":
        return "", 200
    
    try:
        url = MEDICAL_SERVICE_URL + "/patients"
        headers = {**forward_auth_header(), "Content-Type": "application/json"}
        
        resp = requests.request(
            method=request.method,
            url=url,
            headers=headers,
            json=request.get_json() if request.is_json else None,
            params=request.args,
            timeout=30
        )
        
        return jsonify(resp.json()), resp.status_code
    except requests.exceptions.ConnectionError:
        return jsonify({"error": "Medical service unavailable"}), 503
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/patients/<int:patient_id>", methods=["GET", "PUT", "DELETE", "OPTIONS"])
def proxy_patient_by_id(patient_id):
    if request.method == "OPTIONS":
        return "", 200
    
    try:
        url = MEDICAL_SERVICE_URL + "/patients/" + str(patient_id)
        headers = {**forward_auth_header(), "Content-Type": "application/json"}
        
        resp = requests.request(
            method=request.method,
            url=url,
            headers=headers,
            json=request.get_json() if request.is_json else None,
            timeout=30
        )
        
        return jsonify(resp.json()), resp.status_code
    except requests.exceptions.ConnectionError:
        return jsonify({"error": "Medical service unavailable"}), 503
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/medical-records", methods=["GET", "POST", "OPTIONS"])
def proxy_medical_records():
    if request.method == "OPTIONS":
        return "", 200
    
    try:
        url = MEDICAL_SERVICE_URL + "/records"
        headers = {**forward_auth_header(), "Content-Type": "application/json"}
        
        resp = requests.request(
            method=request.method,
            url=url,
            headers=headers,
            json=request.get_json() if request.is_json else None,
            params=request.args,
            timeout=30
        )
        
        return jsonify(resp.json()), resp.status_code
    except requests.exceptions.ConnectionError:
        return jsonify({"error": "Medical service unavailable"}), 503
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/medical-records/<int:record_id>", methods=["GET", "PUT", "DELETE", "OPTIONS"])
def proxy_medical_record_by_id(record_id):
    if request.method == "OPTIONS":
        return "", 200
    
    try:
        url = MEDICAL_SERVICE_URL + "/records/" + str(record_id)
        headers = {**forward_auth_header(), "Content-Type": "application/json"}
        
        resp = requests.request(
            method=request.method,
            url=url,
            headers=headers,
            json=request.get_json() if request.is_json else None,
            timeout=30
        )
        
        return jsonify(resp.json()), resp.status_code
    except requests.exceptions.ConnectionError:
        return jsonify({"error": "Medical service unavailable"}), 503
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/auth/login", methods=["POST", "OPTIONS"])
def proxy_login():
    if request.method == "OPTIONS":
        return "", 200
    
    try:
        resp = requests.post(AUTH_SERVICE_URL + "/login", json=request.get_json(), timeout=30)
        return jsonify(resp.json()), resp.status_code
    except requests.exceptions.ConnectionError:
        return jsonify({"error": "Auth service unavailable"}), 503
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/auth/register", methods=["POST", "OPTIONS"])
def proxy_register():
    if request.method == "OPTIONS":
        return "", 200
    
    try:
        resp = requests.post(AUTH_SERVICE_URL + "/register", json=request.get_json(), timeout=30)
        return jsonify(resp.json()), resp.status_code
    except requests.exceptions.ConnectionError:
        return jsonify({"error": "Auth service unavailable"}), 503
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/auth/users", methods=["GET", "OPTIONS"])
def proxy_users():
    if request.method == "OPTIONS":
        return "", 200
    
    try:
        resp = requests.get(AUTH_SERVICE_URL + "/users", timeout=30)
        return jsonify(resp.json()), resp.status_code
    except requests.exceptions.ConnectionError:
        return jsonify({"error": "Auth service unavailable"}), 503
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/auth/users/<int:user_id>", methods=["DELETE", "OPTIONS"])
def proxy_delete_user(user_id):
    if request.method == "OPTIONS":
        return "", 200
    
    try:
        resp = requests.delete(AUTH_SERVICE_URL + "/users/" + str(user_id), timeout=30)
        return jsonify(resp.json()), resp.status_code
    except requests.exceptions.ConnectionError:
        return jsonify({"error": "Auth service unavailable"}), 503
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/auth/users/<int:user_id>/password", methods=["PUT", "OPTIONS"])
def proxy_update_password(user_id):
    if request.method == "OPTIONS":
        return "", 200
    
    try:
        resp = requests.put(
            AUTH_SERVICE_URL + "/users/" + str(user_id) + "/password",
            json=request.get_json(),
            timeout=30
        )
        return jsonify(resp.json()), resp.status_code
    except requests.exceptions.ConnectionError:
        return jsonify({"error": "Auth service unavailable"}), 503
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/graphql", methods=["GET", "POST"])
def graphql_endpoint():
    if request.method == "GET":
        return """<!DOCTYPE html><html><head><title>GraphQL</title>
        <link rel="stylesheet" href="https://unpkg.com/graphql-playground-react/build/static/css/index.css"/>
        <script src="https://unpkg.com/graphql-playground-react/build/static/js/middleware.js"></script>
        </head><body><div id="root"></div><script>
        window.addEventListener('load',function(){GraphQLPlayground.init(document.getElementById('root'),{endpoint:'/graphql'})})
        </script></body></html>""", 200

    data = request.get_json()
    success, result = graphql_sync(schema, data, context_value=request, debug=True)
    return jsonify(result), 200 if success else 400

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "api-gateway"}), 200

@app.route("/", methods=["GET"])
def index():
    return jsonify({
        "service": "API Gateway",
        "endpoints": ["/patients", "/medical-records", "/auth/login", "/auth/register", "/auth/users", "/graphql", "/health"]
    }), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)