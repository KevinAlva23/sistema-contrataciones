"""Esquema actual: usuarios, vacantes, candidatos, bitácora y notas."""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "usuario",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("usuario", sa.String(), nullable=False),
        sa.Column("nombre", sa.String(), nullable=False),
        sa.Column("rol", sa.String(), nullable=False),
        sa.Column("clave_hash", sa.String(), nullable=False),
        sa.Column("activo", sa.Boolean(), nullable=False),
        sa.Column("version_token", sa.Integer(), nullable=False),
        sa.Column("creado", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_usuario_usuario", "usuario", ["usuario"], unique=True)

    op.create_table(
        "vacante",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("titulo", sa.String(), nullable=False),
        sa.Column("area", sa.String(), nullable=False),
        sa.Column("abierta", sa.Boolean(), nullable=False),
        sa.Column("creado", sa.DateTime(), nullable=False),
    )

    op.create_table(
        "candidato",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("nombre", sa.String(), nullable=False),
        sa.Column("email", sa.String(), nullable=False),
        sa.Column("telefono", sa.String(), nullable=False),
        sa.Column("vacante_id", sa.Integer(), nullable=False),
        sa.Column("estado", sa.String(), nullable=False),
        sa.Column("evaluacion", sa.Integer(), nullable=False),
        sa.Column("notas", sa.String(), nullable=False),
        sa.Column("salario", sa.Integer(), nullable=False),
        sa.Column("oferta_solicitada", sa.Boolean(), nullable=False),
        sa.Column("oferta_aprobada", sa.Boolean(), nullable=False),
        sa.Column("motivo_rechazo", sa.String(), nullable=False),
        sa.Column("creado", sa.DateTime(), nullable=False),
        sa.Column("actualizado", sa.DateTime(), nullable=False),
        sa.Column("conservar_hasta", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["vacante_id"], ["vacante.id"]),
    )
    op.create_index("ix_candidato_email", "candidato", ["email"], unique=True)

    op.create_table(
        "bitacora",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("fecha", sa.DateTime(), nullable=False),
        sa.Column("usuario", sa.String(), nullable=False),
        sa.Column("accion", sa.String(), nullable=False),
        sa.Column("candidato_id", sa.Integer(), nullable=True),
    )
    op.create_index("ix_bitacora_candidato_id", "bitacora", ["candidato_id"])

    op.create_table(
        "nota",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("candidato_id", sa.Integer(), nullable=False),
        sa.Column("autor", sa.String(), nullable=False),
        sa.Column("texto", sa.String(), nullable=False),
        sa.Column("fecha", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["candidato_id"], ["candidato.id"]),
    )
    op.create_index("ix_nota_candidato_id", "nota", ["candidato_id"])


def downgrade() -> None:
    for tabla in ("nota", "bitacora", "candidato", "vacante", "usuario"):
        op.drop_table(tabla)
