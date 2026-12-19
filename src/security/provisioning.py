"""
One-time production account recovery endpoint.

This endpoint is intended only for a controlled credential recovery deployment.
It is disabled unless a high-entropy secret and two strong password values are
present in the production environment. A durable audit marker makes the action
one-time even if the endpoint is called more than once.
"""
from __future__ import annotations

import hmac
import json
import os
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Header, HTTPException, Request, status

from src.security.auth import hash_password, validate_password_strength
from src.storage.db import UserRepository

provisioning_router = APIRouter(tags=["Internal Account Recovery"])

_RECOVERY_ACTION = "MECHVISTA_PRODUCTION_ACCOUNT_RECOVERY_V1"


@provisioning_router.post("/api/v2/internal/provisioning/recover-production-accounts")
def recover_production_accounts(
    request: Request,
    x_mechvista_provisioning_secret: str | None = Header(default=None),
) -> dict[str, object]:
    """Create or reset only the named admin/operator accounts, exactly once."""
    expected_secret = os.environ.get("MECHVISTA_PROVISIONING_SECRET", "")
    if (
        not expected_secret
        or not x_mechvista_provisioning_secret
        or not hmac.compare_digest(expected_secret, x_mechvista_provisioning_secret)
    ):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found.")

    passwords = {
        "admin": os.environ.get("MECHVISTA_RECOVERY_ADMIN_PASSWORD", ""),
        "operator": os.environ.get("MECHVISTA_RECOVERY_OPERATOR_PASSWORD", ""),
    }
    for password in passwords.values():
        valid, _ = validate_password_strength(password, min_length=15)
        if not valid:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Account recovery is not correctly configured.",
            )

    user_repo = UserRepository()
    if user_repo.engine.backend != "postgresql":
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Production PostgreSQL storage is required.",
        )

    now = datetime.now(timezone.utc).isoformat()
    client_ip = request.client.host if request.client else "unknown"
    created: list[str] = []
    updated: list[str] = []
    accounts = (
        ("admin", "admin@factory.local", "ADMIN", passwords["admin"]),
        ("operator", "operator@factory.local", "OPERATOR", passwords["operator"]),
    )
    placeholder = user_repo._ph

    # Keep both account changes and the one-time audit marker in one transaction.
    with user_repo.engine.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            f"SELECT 1 FROM audit_logs WHERE action = {placeholder} LIMIT 1;",
            (_RECOVERY_ACTION,),
        )
        if cursor.fetchone():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Production account recovery has already been completed.",
            )

        for username, email, role, password in accounts:
            password_hash, salt = hash_password(password)
            cursor.execute(
                f"SELECT user_id FROM users WHERE username = {placeholder} FOR UPDATE;",
                (username,),
            )
            row = cursor.fetchone()
            if row:
                user_id = row["user_id"] if hasattr(row, "keys") else row[0]
                cursor.execute(
                    f"""
                    UPDATE users
                    SET password_hash = {placeholder},
                        salt = {placeholder},
                        role = {placeholder},
                        is_active = 1
                    WHERE user_id = {placeholder};
                    """,
                    (password_hash, salt, role, user_id),
                )
                updated.append(username)
            else:
                user_id = f"user_{uuid.uuid4().hex[:16]}"
                cursor.execute(
                    f"""
                    INSERT INTO users
                        (user_id, username, email, password_hash, salt, role, is_active, created_at)
                    VALUES
                        ({placeholder}, {placeholder}, {placeholder}, {placeholder},
                         {placeholder}, {placeholder}, 1, {placeholder});
                    """,
                    (user_id, username, email, password_hash, salt, role, now),
                )
                created.append(username)

        cursor.execute(
            f"""
            INSERT INTO audit_logs
                (request_id, timestamp, user_id, action, resource_type, resource_id,
                 client_ip, status_code, details_json)
            VALUES
                ({placeholder}, {placeholder}, NULL, {placeholder}, 'auth',
                 'admin,operator', {placeholder}, 200, {placeholder});
            """,
            (
                f"credential_recovery_{uuid.uuid4().hex[:12]}",
                now,
                _RECOVERY_ACTION,
                client_ip,
                json.dumps({"created": created, "updated": updated}),
            ),
        )

    return {
        "status": "completed",
        "created": created,
        "updated": updated,
        "password_policy": "passed",
        "one_time": True,
    }
