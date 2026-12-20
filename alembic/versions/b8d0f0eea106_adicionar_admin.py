"""adicionar admin

Revision ID: b8d0f0eea106
Revises: ee1085a9780e
Create Date: 2025-08-10 17:16:12.738396

"""
from alembic import op
from typing import Sequence, Union
import sqlalchemy as sa
from sqlalchemy import text
import os, secrets, hashlib, json
import uuid



# revision identifiers, used by Alembic.
revision: str = 'b8d0f0eea106'
down_revision: Union[str, Sequence[str], None] = 'ee1085a9780e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    conn = op.get_bind()
    admin_email = os.getenv("SEED_ADMIN_EMAIL", "admin@local.com")
    admin_nome  = os.getenv("SEED_ADMIN_NAME", "Admin")

    exists = conn.execute(
        text("SELECT 1 FROM cliente WHERE email = :email LIMIT 1"),
        {"email": admin_email},
    ).fetchone()
    if exists:
        print(f"[seed-admin] Já existe admin com email {admin_email}. Nada a fazer.")
        return

    api_key = str(uuid.uuid4())

    roles_json = json.dumps(["admin:cliente", "user:cliente"])  # <-- preparar o JSON

    conn.execute(
        text("""
            INSERT INTO cliente (nome, email, api_key, roles)
            VALUES (:nome, :email, :api_key, CAST(:roles AS JSONB))
        """),
        {
            "nome": admin_nome,
            "email": admin_email,
            "api_key": api_key,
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
    admin_email = os.getenv("SEED_ADMIN_EMAIL", "admin@local.com")
    conn.execute(text("DELETE FROM cliente WHERE email = :email"), {"email": admin_email})