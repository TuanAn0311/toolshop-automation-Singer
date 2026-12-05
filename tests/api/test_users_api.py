"""Sprint 2 user API validation and authentication tests."""
import pytest

from conftest import new_email, register_user, strong_password

pytestmark = [pytest.mark.api, pytest.mark.regression]


def test_register_empty_body_returns_422_field_errors(api):
    """Goal: validate required registration fields.
    Precondition: the registration body is empty.
    Expected: 422 response includes email and password errors."""
    response = api.post("/users/register", data={})
    assert response.status == 422, response.text()
    errors = response.json()
    assert "email" in errors and "password" in errors


def test_users_me_with_token_returns_own_profile(api, auth_headers, test_user):
    """Goal: verify bearer token authentication.
    Precondition: a session user and access token are available.
    Expected: the profile belongs to the fixture user."""
    response = api.get("/users/me", headers=auth_headers)
    assert response.status == 200, response.text()
    assert response.json()["email"] == test_user["email"]


def test_register_response_does_not_expose_password(api):
    """Goal: verify that registration keeps password data private.
    Precondition: the registration uses a new email and a strong password.
    Expected: registration succeeds and its response excludes the password field."""
    response = register_user(api, new_email(), strong_password())
    assert response.status == 201, f"Registration returned HTTP {response.status}"
    exposes_password = "password" in response.json()
    assert not exposes_password, "Registration response includes the password field"


def test_login_with_own_account_returns_bearer_token(api, test_user):
    """Goal: verify that login issues a bearer token for a registered user.
    Precondition: the test uses its own registered account.
    Expected: HTTP 200 with token type bearer and a non-empty access token."""
    credentials = {"email": test_user["email"], "password": test_user["password"]}
    response = api.post("/users/login", data=credentials)
    assert response.status == 200, f"Login returned HTTP {response.status}"
    body = response.json()
    token_type = body.get("token_type")
    assert token_type == "bearer"
    token = body.get("access_token")
    has_access_token = isinstance(token, str) and bool(token.strip())
    assert has_access_token, "Login response needs a non-empty access token"
