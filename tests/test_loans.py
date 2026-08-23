from app.models import Book


def test_borrow_book_success(client, member_headers, book):
    resp = client.post("/api/v1/loans", json={"book_id": book.id}, headers=member_headers)
    assert resp.status_code == 201
    assert resp.get_json()["overdue"] is False


def test_borrow_unavailable_book(client, db, member_headers, book):
    book.available = False
    db.session.commit()
    resp = client.post("/api/v1/loans", json={"book_id": book.id}, headers=member_headers)
    assert resp.status_code == 409


def test_borrow_max_active_loans(client, db, member_headers, member_user, author):
    for i in range(3):
        b = Book(title=f"Livre {i}", isbn=f"999000000{i}", author_id=author.id)
        db.session.add(b)
        db.session.commit()
        resp = client.post("/api/v1/loans", json={"book_id": b.id}, headers=member_headers)
        assert resp.status_code == 201

    extra = Book(title="Livre en trop", isbn="9990000099", author_id=author.id)
    db.session.add(extra)
    db.session.commit()
    resp = client.post("/api/v1/loans", json={"book_id": extra.id}, headers=member_headers)
    assert resp.status_code == 409


def test_return_book(client, member_headers, book):
    borrow_resp = client.post("/api/v1/loans", json={"book_id": book.id}, headers=member_headers)
    loan_id = borrow_resp.get_json()["id"]

    return_resp = client.patch(f"/api/v1/loans/{loan_id}/return", headers=member_headers)
    assert return_resp.status_code == 200
    assert return_resp.get_json()["returned_at"] is not None

    book_resp = client.get(f"/api/v1/books/{book.id}")
    assert book_resp.get_json()["available"] is True


def test_return_book_forbidden_for_other_member(client, db, member_headers, book, author):
    from app.models import User

    other = User(email="other@biblio.test", username="otheruser", role="member")
    other.set_password("password123")
    db.session.add(other)
    db.session.commit()

    borrow_resp = client.post("/api/v1/loans", json={"book_id": book.id}, headers=member_headers)
    loan_id = borrow_resp.get_json()["id"]

    other_login = client.post(
        "/api/v1/auth/login", json={"email": "other@biblio.test", "password": "password123"}
    )
    other_headers = {"Authorization": f"Bearer {other_login.get_json()['access_token']}"}

    resp = client.patch(f"/api/v1/loans/{loan_id}/return", headers=other_headers)
    assert resp.status_code == 403


def test_my_loans_only_shows_own(client, member_headers, book):
    client.post("/api/v1/loans", json={"book_id": book.id}, headers=member_headers)
    resp = client.get("/api/v1/loans/me", headers=member_headers)
    assert resp.status_code == 200
    assert resp.get_json()["meta"]["total_items"] == 1


def test_all_loans_requires_staff(client, member_headers):
    resp = client.get("/api/v1/loans", headers=member_headers)
    assert resp.status_code == 403
