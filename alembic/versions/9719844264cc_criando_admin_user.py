"""criando admin user

Revision ID: 9719844264cc
Revises: 675d7b498e84
Create Date: 2025-08-09 20:53:13.890904

"""
from alembic import op
from typing import Sequence, Union
import sqlalchemy as sa
from sqlalchemy import text
import os, secrets, hashlib, json


revision: str = '9719844264cc'
down_revision: Union[str, Sequence[str], None] = '675d7b498e84'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def hash_api_key(api_key: str) -> str:
    return hashlib.sha256((api_key).encode()).hexdigest()

def upgrade():
    conn = op.get_bind()
    admin_email = os.getenv("SEED_ADMIN_EMAIL", "admin@local")
    admin_nome  = os.getenv("SEED_ADMIN_NAME", "Admin")

    exists = conn.execute(
        text("SELECT 1 FROM cliente WHERE email = :email LIMIT 1"),
        {"email": admin_email},
    ).fetchone()
    if exists:
        print(f"[seed-admin] Já existe admin com email {admin_email}. Nada a fazer.")
        return

    api_key = secrets.token_urlsafe(32)
    api_key_hash = hash_api_key(api_key)

    roles_json = json.dumps(["admin"])  # <-- preparar o JSON

    conn.execute(
        text("""
            INSERT INTO cliente (nome, email, api_key_hash, roles)
            VALUES (:nome, :email, :api_key_hash, CAST(:roles AS JSONB))
        """),
        {
            "nome": admin_nome,
            "email": admin_email,
            "api_key_hash": api_key_hash,
            "roles": roles_json,
        },
    )

    print("\n" + "="*60)
    print(" USUÁRIO ADMIN CRIADO")
    print(f" Email:  {admin_email}")
    print(f" API Key (copie e guarde): {api_key}")
    print("="*60 + "\n")

def downgrade() -> None:
    conn = op.get_bind()
    admin_email = os.getenv("SEED_ADMIN_EMAIL", "admin@local")
    conn.execute(text("DELETE FROM cliente WHERE email = :email"), {"email": admin_email})