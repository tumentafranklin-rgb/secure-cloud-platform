from flask import Flask, jsonify, request

app = Flask(__name__)

equipment = [
    {"id": 1, "name": "Radio", "status": "ready"},
    {"id": 2, "name": "Generator", "status": "repair"},
]

ALLOWED_STATUS = {"ready", "repair", "retired"}


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/equipment")
def list_equipment():
    return jsonify(equipment)


@app.post("/equipment")
def add_equipment():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Send JSON data"), 400

    name = data.get("name")
    status = data.get("status", "ready")

    if not isinstance(name, str) or not name.strip():
        return jsonify(error="Name is required"), 400
    if not isinstance(status, str) or status not in ALLOWED_STATUS:
        return jsonify(error="Status is not allowed"), 400

    item = {"id": len(equipment) + 1, "name": name.strip(), "status": status}
    equipment.append(item)
    return jsonify(item), 201