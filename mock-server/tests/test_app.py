import pytest
from app import app
import json

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_get_customers_pagination(client):
    rv = client.get('/api/customers?page=1&limit=5')
    assert rv.status_code == 200
    json_data = rv.get_json()
    assert len(json_data['data']) == 5
    assert json_data['page'] == 1
    assert json_data['limit'] == 5
    assert json_data['total'] == 50

def test_get_customers_default_pagination(client):
    rv = client.get('/api/customers')
    assert rv.status_code == 200
    json_data = rv.get_json()
    # Default limit in app.py is 10
    assert len(json_data['data']) == 10
    assert json_data['page'] == 1

def test_get_customers_out_of_range(client):
    rv = client.get('/api/customers?page=11&limit=5')
    assert rv.status_code == 200
    json_data = rv.get_json()
    assert len(json_data['data']) == 0
