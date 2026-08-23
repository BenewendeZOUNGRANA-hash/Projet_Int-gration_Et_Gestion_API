import pytest
from app import create_app
from app.extensions import db as _db
from app.models import User, Author, Book


@pytest.fixture()
def app():
    app = create_app("testing")
    with app.app_context():
        _db.create_all()
        yield app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def db(app):
    return _db


@pytest.fixture()
def staff_user(db):
    user = User(email="staff@biblio.test", username="staffuser", role="staff")
    user.set_password("password123")
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture()
def member_user(db):
    user = User(email="member@biblio.test", username="memberuser", role="member")
    user.set_password("password123")
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture()
def author(db):
    author = Author(name="Amadou Kourouma", nationality="Ivoirienne")
    db.session.add(author)
    db.session.commit()
    return author


@pytest.fixture()
def book(db, author):
    book = Book(title="Les Soleils des independances", isbn="9782020018225", year=1968, author_id=author.id)
    db.session.add(book)
    db.session.commit()
    return book


def auth_headers(client, email, password):
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    token = resp.get_json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def staff_headers(client, staff_user):
    return auth_headers(client, "staff@biblio.test", "password123")


@pytest.fixture()
def member_headers(client, member_user):
    return auth_headers(client, "member@biblio.test", "password123")
