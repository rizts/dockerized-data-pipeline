from flask import Flask, request, jsonify
import json
import os

app = Flask(__name__)

# Load data
DATA_FILE = os.path.join(os.path.dirname(__file__), 'data', 'customers.json')
with open(DATA_FILE, 'r') as f:
    customers_data = json.load(f)

@app.route('/api/customers', methods=['GET'])
def get_customers():
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 10))
    
    start = (page - 1) * limit
    end = start + limit
    
    paged_data = customers_data[start:end]
    
    return jsonify({
        "data": paged_data,
        "total": len(customers_data),
        "page": page,
        "limit": limit,
        "total_pages": (len(customers_data) + limit - 1) // limit
    })

if __name__ == '__main__':
    print(f"Starting Mock Server on 0.0.0.0:5000...")
    app.run(host='0.0.0.0', port=5000)
