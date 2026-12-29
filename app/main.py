from flask import Flask, jsonify, request

app = Flask(__name__)

# Made-up practice data
equipment = [
    {"id": 1, "name": "Radio", "status": "ready", "quantity": 12, "minimum": 10},
    {"id": 2, "name": "Generator", "status": "ready", "quantity": 3, "minimum": 5},
    {"id": 3, "name": "Water Pump", "status": "repair", "quantity": 2, "minimum": 2},
]

ALLOWED_STATUS = {"ready", "repair", "retired"}


def is_count(value):
    return type(value) is int and value >= 0


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/equipment")
def list_equipment():
    return jsonify(equipment)


@app.get("/low-stock")
def low_stock():
    result = []
    for item in equipment:
        if item["status"] != "retired" and item["quantity"] < item["minimum"]:
            needed = item["minimum"] - item["quantity"]
            result.append({"name": item["name"], "order": needed})
    return jsonify(result)


@app.get("/readiness")
def readiness():
    active = [item for item in equipment if item["status"] != "retired"]
    total = sum(item["quantity"] for item in active)
    ready = sum(item["quantity"] for item in active if item["status"] == "ready")
    percent = round(ready / total * 100, 1) if total else 0
    return jsonify(ready=ready, total=total, percent=percent)


@app.post("/equipment")
def add_equipment():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Send JSON data"), 400

    name = data.get("name")
    status = data.get("status", "ready")
    quantity = data.get("quantity", 0)
    minimum = data.get("minimum", 0)

    if not isinstance(name, str) or not name.strip():
        return jsonify(error="Name is required"), 400
    if not isinstance(status, str) or status not in ALLOWED_STATUS:
        return jsonify(error="Status is not allowed"), 400
    if not is_count(quantity) or not is_count(minimum):
        return jsonify(error="Quantity and minimum must be 0 or more"), 400

    item = {
        "id": len(equipment) + 1,
        "name": name.strip(),
        "status": status,
        "quantity": quantity,
        "minimum": minimum,
    }
    equipment.append(item)
    return jsonify(item), 201