from fastapi.testclient import TestClient

import app as inventory_app


def test_product_crud_and_validation(tmp_path, monkeypatch):
    # Use a temporary database so tests never change the real inventory.
    monkeypatch.setattr(inventory_app, "DATABASE_PATH", tmp_path / "test.db")

    with TestClient(inventory_app.app) as client:
        # Health check
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

        # Create
        response = client.post(
            "/products",
            json={"name": "Laptop", "price": 45000, "quantity": 10},
        )
        assert response.status_code == 201
        product_id = response.json()["id"]
        assert response.json()["name"] == "Laptop"

        # Read all
        response = client.get("/products")
        assert response.status_code == 200
        assert len(response.json()) == 1

        # Read one
        response = client.get(f"/products/{product_id}")
        assert response.status_code == 200
        assert response.json()["quantity"] == 10

        # Update
        response = client.put(
            f"/products/{product_id}",
            json={"name": "Dell Laptop", "price": 50000, "quantity": 15},
        )
        assert response.status_code == 200
        assert response.json()["name"] == "Dell Laptop"
        assert response.json()["quantity"] == 15

        # Reject invalid price
        response = client.post(
            "/products",
            json={"name": "Phone", "price": 0, "quantity": 2},
        )
        assert response.status_code == 422

        # Delete
        response = client.delete(f"/products/{product_id}")
        assert response.status_code == 200

        # Missing product returns 404
        response = client.get(f"/products/{product_id}")
        assert response.status_code == 404
