from __future__ import annotations

import os
from functools import lru_cache
from typing import Any

import httpx
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

AUTH0_DOMAIN = os.getenv("AUTH0_DOMAIN")
AUTH0_AUDIENCE = os.getenv("AUTH0_AUDIENCE")
AUTH0_ALGORITHMS = ["RS256"]
AUTH0_ADMIN_PERMISSION = os.getenv("AUTH0_ADMIN_PERMISSION", "avaliacoes:admin")
AUTH0_ROLES_CLAIM = os.getenv("AUTH0_ROLES_CLAIM", "roles")

security = HTTPBearer(auto_error=False)


def _auth0_configuration() -> tuple[str, str]:
    if not AUTH0_DOMAIN or not AUTH0_AUDIENCE:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Auth0 is not configured",
        )
    return AUTH0_DOMAIN, AUTH0_AUDIENCE


@lru_cache(maxsize=1)
def _get_jwks() -> dict[str, Any]:
    domain, _ = _auth0_configuration()
    response = httpx.get(f"https://{domain}/.well-known/jwks.json", timeout=10.0)
    response.raise_for_status()
    return response.json()


def _get_rsa_key(token: str) -> dict[str, Any]:
    jwks = _get_jwks()
    header = jwt.get_unverified_header(token)
    for key in jwks.get("keys", []):
        if key.get("kid") == header.get("kid"):
            return {field: key[field] for field in ("kty", "kid", "use", "n", "e") if field in key}
    
    _get_jwks.cache_clear()
    jwks = _get_jwks()
    for key in jwks.get("keys", []):
        if key.get("kid") == header.get("kid"):
            return {field: key[field] for field in ("kty", "kid", "use", "n", "e") if field in key}

    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Key not found")


def verify_token(credentials: HTTPAuthorizationCredentials | None = Depends(security)) -> dict[str, Any]:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer token")

    domain, audience = _auth0_configuration()

    try:
        rsa_key = _get_rsa_key(credentials.credentials)
        payload = jwt.decode(
            credentials.credentials,
            rsa_key,
            algorithms=AUTH0_ALGORITHMS,
            audience=audience,
            issuer=f"https://{domain}/",
        )
        return payload
    except JWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc


def require_permission(permission: str):
    def checker(payload: dict[str, Any] = Depends(verify_token)) -> dict[str, Any]:
        if permission not in _extract_permissions(payload):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return payload

    return checker


def require_admin():
    def checker(payload: dict[str, Any] = Depends(verify_token)) -> dict[str, Any]:
        if not _is_admin(payload):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin permission required",
            )
        return payload

    return checker


def _extract_permissions(payload: dict[str, Any]) -> set[str]:
    permissions = payload.get("permissions", [])
    if isinstance(permissions, str):
        permissions = permissions.split()

    if not isinstance(permissions, list):
        permissions = []

    roles = payload.get(AUTH0_ROLES_CLAIM, [])
    if isinstance(roles, str):
        roles = roles.split()

    if isinstance(roles, list):
        permissions = permissions + roles

    scope = payload.get("scope", "")
    if isinstance(scope, str):
        permissions = permissions + scope.split()

    return {item for item in permissions if isinstance(item, str)}


def _is_admin(payload: dict[str, Any]) -> bool:
    permissions = _extract_permissions(payload)
    return AUTH0_ADMIN_PERMISSION in permissions or "admin" in permissions
