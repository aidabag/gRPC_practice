from flask import Flask, jsonify, request, send_from_directory
import grpc
import os
import glossary_pb2
import glossary_pb2_grpc

app = Flask(__name__, static_folder="static", static_url_path="/static")

# gRPC connection
GRPC_HOST = os.getenv("GRPC_HOST", "grpc")
GRPC_PORT = os.getenv("GRPC_PORT", "50051")
channel = grpc.insecure_channel(f"{GRPC_HOST}:{GRPC_PORT}")
stub = glossary_pb2_grpc.GlossaryStub(channel)

# ----------------- API Endpoints -----------------

@app.route("/api/terms", methods=["GET"])
def list_terms():
    limit = int(request.args.get("limit") or 0)
    offset = int(request.args.get("offset") or 0)
    req = glossary_pb2.ListTermsRequest(limit=limit, offset=offset)
    resp = stub.ListTerms(req)
    terms = [dict(
        id=t.id,
        term=t.term,
        definition=t.definition,
        sources=list(t.sources),
        related_ids=list(t.related_ids)
    ) for t in resp.terms]
    return jsonify(terms)

@app.route("/api/term/<term_id>", methods=["GET"])
def get_term(term_id):
    req = glossary_pb2.GetTermRequest(id=term_id)
    try:
        t = stub.GetTerm(req)
        return jsonify(dict(
            id=t.id,
            term=t.term,
            definition=t.definition,
            sources=list(t.sources),
            related_ids=list(t.related_ids)
        ))
    except grpc.RpcError as e:
        return jsonify({"error": e.details()}), 404

@app.route("/api/search", methods=["GET"])
def search():
    q = request.args.get("q", "")
    maxr = int(request.args.get("max", 10))
    req = glossary_pb2.SearchRequest(query=q, max_results=maxr)
    resp = stub.SearchTerms(req)
    terms = [dict(
        id=t.id,
        term=t.term,
        definition=t.definition,
        sources=list(t.sources),
        related_ids=list(t.related_ids)
    ) for t in resp.terms]
    return jsonify(terms)

@app.route("/api/term", methods=["POST"])
def add_term():
    data = request.get_json()
    if not data or "term" not in data:
        return jsonify({"error": "body with term required"}), 400
    term_pb = glossary_pb2.Term(
        id=str(data.get("id", "")),
        term=data.get("term", ""),
        definition=data.get("definition", ""),
        sources=data.get("sources", []),
        related_ids=data.get("related_ids", [])
    )
    req = glossary_pb2.AddTermRequest(term=term_pb)
    resp = stub.AddTerm(req)
    status = 200 if resp.ok else 400
    return jsonify({"ok": resp.ok, "message": resp.message}), status

@app.route("/api/term/<term_id>", methods=["PUT"])
def update_term(term_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "body required"}), 400
    term_pb = glossary_pb2.Term(
        id=str(term_id),
        term=data.get("term", ""),
        definition=data.get("definition", ""),
        sources=data.get("sources", []),
        related_ids=data.get("related_ids", [])
    )
    req = glossary_pb2.UpdateTermRequest(term=term_pb)
    resp = stub.UpdateTerm(req)
    status = 200 if resp.ok else 404
    return jsonify({"ok": resp.ok, "message": resp.message}), status

@app.route("/api/term/<term_id>", methods=["DELETE"])
def delete_term(term_id):
    req = glossary_pb2.DeleteTermRequest(id=str(term_id))
    resp = stub.DeleteTerm(req)
    status = 200 if resp.ok else 404
    return jsonify({"ok": resp.ok, "message": resp.message}), status

@app.route("/api/graph", methods=["GET"])
def graph():
    req = glossary_pb2.ListTermsRequest(limit=0, offset=0)
    resp = stub.ListTerms(req)
    nodes = []
    edges = []
    for t in resp.terms:
        nodes.append({
            "id": t.id,
            "label": t.term,
            "title": t.definition.replace('\n','<br>')
        })
        for rid in t.related_ids:
            edges.append({"from": t.id, "to": rid})
    return jsonify({"nodes": nodes, "edges": edges})

# ----------------- Static Frontend -----------------

@app.route("/", methods=["GET"])
def index():
    return send_from_directory("static", "index.html")

@app.route("/graph", methods=["GET"])
def graph_page():
    return send_from_directory("static", "graph.html")

# ----------------- Run -----------------

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
