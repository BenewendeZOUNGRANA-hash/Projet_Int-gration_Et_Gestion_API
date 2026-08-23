def test_list_authors(client, author):
    resp = client.get("/api/v1/authors")
    assert resp.status_code == 200
    assert len(resp.get_json()) == 1


def test_get_author_404(client):
    resp = client.get("/api/v1/authors/999")
    assert resp.status_code == 404


def test_get_author_books(client, author, book):
    resp = client.get(f"/api/v1/authors/{author.id}/books")
    assert resp.status_code == 200
    assert resp.get_json()[0]["title"] == book.title


def test_create_author_requires_staff(client, member_headers):
    resp = client.post("/api/v1/authors", json={"name": "Test"}, headers=member_headers)
    assert resp.status_code == 403


def test_create_author_as_staff(client, staff_headers):
    resp = client.post(
        "/api/v1/authors", json={"name": "Ahmadou Kourouma"}, headers=staff_headers
    )
    assert resp.status_code == 201


def test_update_author(client, staff_headers, author):
    resp = client.put(
        f"/api/v1/authors/{author.id}", json={"bio": "Ecrivain ivoirien"}, headers=staff_headers
    )
    assert resp.status_code == 200
    assert resp.get_json()["bio"] == "Ecrivain ivoirien"


def test_delete_author(client, staff_headers, author):
    resp = client.delete(f"/api/v1/authors/{author.id}", headers=staff_headers)
    assert resp.status_code == 204
