def test_list_books_public(client, book):
    resp = client.get("/api/v1/books")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["meta"]["total_items"] == 1
    assert body["data"][0]["title"] == book.title


def test_get_book_404(client):
    resp = client.get("/api/v1/books/999")
    assert resp.status_code == 404
    assert "error" in resp.get_json()


def test_create_book_requires_staff(client, member_headers, author):
    resp = client.post(
        "/api/v1/books",
        json={"title": "Nouveau", "isbn": "1111111111", "author_id": author.id},
        headers=member_headers,
    )
    assert resp.status_code == 403


def test_create_book_as_staff(client, staff_headers, author):
    resp = client.post(
        "/api/v1/books",
        json={"title": "Nouveau", "isbn": "1111111111", "author_id": author.id},
        headers=staff_headers,
    )
    assert resp.status_code == 201
    assert resp.get_json()["available"] is True


def test_create_book_duplicate_isbn(client, staff_headers, author, book):
    resp = client.post(
        "/api/v1/books",
        json={"title": "Autre", "isbn": book.isbn, "author_id": author.id},
        headers=staff_headers,
    )
    assert resp.status_code == 409


def test_delete_book_as_staff(client, staff_headers, book):
    resp = client.delete(f"/api/v1/books/{book.id}", headers=staff_headers)
    assert resp.status_code == 204


def test_search_books(client, book):
    resp = client.get("/api/v1/books?search=Soleils")
    assert resp.status_code == 200
    assert resp.get_json()["meta"]["total_items"] == 1
