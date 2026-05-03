from flask import Flask, request, jsonify, send_from_directory
from backend.order_tracker import OrderTracker
from backend.in_memory_storage import InMemoryStorage

app = Flask(__name__, static_folder='../frontend')
in_memory_storage = InMemoryStorage()
order_tracker = OrderTracker(in_memory_storage)

def error_response(message, status_code):
    return jsonify({"error": message}), status_code

@app.route('/')
def serve_index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory(app.static_folder, filename)

@app.route('/api/orders', methods=['POST'])
def add_order_api():
    data = request.get_json(silent=True) or {}
    try:
        order = order_tracker.add_order(
            data.get("order_id"),
            data.get("item_name"),
            data.get("quantity"),
            data.get("customer_id"),
            data.get("status", "pending"),
        )
    except ValueError as error:
        if "already exists" in str(error):
            return error_response(str(error), 409)
        return error_response(str(error), 400)

    return jsonify(order), 201

@app.route('/api/orders/<string:order_id>', methods=['GET'])
def get_order_api(order_id):
    try:
        order = order_tracker.get_order_by_id(order_id)
    except ValueError as error:
        return error_response(str(error), 400)

    if order is None:
        return error_response(f"Order with ID '{order_id}' was not found.", 404)
    return jsonify(order), 200

@app.route('/api/orders/<string:order_id>/status', methods=['PUT'])
def update_order_status_api(order_id):
    data = request.get_json(silent=True) or {}
    try:
        updated_order = order_tracker.update_order_status(
            order_id,
            data.get("new_status"),
        )
    except LookupError as error:
        return error_response(str(error), 404)
    except ValueError as error:
        return error_response(str(error), 400)

    return jsonify(updated_order), 200

@app.route('/api/orders', methods=['GET'])
def list_orders_api():
    status = request.args.get("status")
    try:
        if status is None:
            orders = order_tracker.list_all_orders()
        else:
            orders = order_tracker.list_orders_by_status(status)
    except ValueError as error:
        return error_response(str(error), 400)

    return jsonify(orders), 200

if __name__ == '__main__':
    app.run(host="0.0.0.0", debug=True)
