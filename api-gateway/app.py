from flask import Flask, request, jsonify
from flask_cors import CORS
from ariadne import load_schema_from_path, make_executable_schema, graphql_sync
from resolvers import query, mutation

type_defs = load_schema_from_path("schema.graphql")
schema = make_executable_schema(type_defs, query, mutation)

app = Flask(__name__)
CORS(app)

@app.route("/graphql", methods=["GET", "POST"])
def graphql():
    if request.method == "GET":
        return """
        <!DOCTYPE html>
        <html>
        <head>
          <title>GraphQL</title>
          <link rel="stylesheet" href="https://unpkg.com/graphql-playground-react/build/static/css/index.css" />
          <link rel="shortcut icon" href="https://graphql.org/favicon.ico" />
          <script src="https://unpkg.com/graphql-playground-react/build/static/js/middleware.js"></script>
        </head>
        <body>
          <div id="root"></div>
          <script>
            window.addEventListener('load', function () {
              GraphQLPlayground.init(document.getElementById('root'), {
                endpoint: '/graphql'
              })
            })
          </script>
        </body>
        </html>
        """, 200

    data = request.get_json()
    success, result = graphql_sync(
        schema,
        data,
        context_value=request,
        debug=True
    )
    return jsonify(result), 200 if success else 400


@app.get("/health")
def health():
    return {"status": "ok"}
