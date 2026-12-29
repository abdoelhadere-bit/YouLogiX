from datetime import datetime, timedelta, timezone

import pytest
from jwt.exceptions import InvalidTokenError

from app.features.auth import security
from app.features.auth.model import Role


def test_password_hash_can_be_verified():
    password_hash = security.hash_password("un-mot-de-passe-solide")

    assert password_hash != "un-mot-de-passe-solide"
    assert security.verify_password("un-mot-de-passe-solide", password_hash)
    assert not security.verify_password("mauvais-mot-de-passe", password_hash)


def test_access_token_contains_user_id_role_and_expiration():
    token = security.create_access_token(user_id=7, role=Role.CLIENT_EXPEDITEUR)

    payload = security.decode_access_token(token)

    assert payload["sub"] == "7"
    assert payload["role"] == "CLIENT_EXPEDITEUR"
    assert "exp" in payload


def test_expired_access_token_is_rejected(monkeypatch):
    monkeypatch.setattr(security.settings, "access_token_expire_minutes", -1)
    token = security.create_access_token(user_id=7, role=Role.LIVREUR)

    with pytest.raises(InvalidTokenError):
        security.decode_access_token(token)


def test_falsified_access_token_is_rejected():
    token = security.create_access_token(user_id=7, role=Role.LIVREUR)
    falsified_token = token[:-1] + ("a" if token[-1] != "a" else "b")

    with pytest.raises(InvalidTokenError):
        security.decode_access_token(falsified_token)
