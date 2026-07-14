"""create game, player, property tables

Revision ID: 0001_initial
Revises:
Create Date: 2026-07-13

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "0001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

game_status = sa.Enum("waiting", "in_progress", "finished", name="game_status")
color_group = sa.Enum(
    "brown",
    "light_blue",
    "pink",
    "orange",
    "red",
    "yellow",
    "green",
    "dark_blue",
    "railroad",
    "utility",
    name="color_group",
)


def upgrade() -> None:
    # SQLite represents these as VARCHAR + CHECK constraint automatically
    # when the Enum is used in a column below - no separate CREATE TYPE step.
    op.create_table(
        "game",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("join_code", sa.String(length=8), nullable=False),
        sa.Column("status", game_status, nullable=False, server_default="waiting"),
        # Not a DB-level FK: SQLite can't ALTER TABLE ADD CONSTRAINT, which
        # is what resolving this circular reference after the fact would
        # require. Enforced at the application layer instead.
        sa.Column("current_turn_player_id", sa.Integer(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
        ),
    )
    op.create_index("ix_game_join_code", "game", ["join_code"], unique=True)

    op.create_table(
        "player",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "game_id", sa.Integer(), sa.ForeignKey("game.id"), nullable=False
        ),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.Column("balance", sa.Numeric(10, 2), nullable=False, server_default="1500.00"),
        sa.Column("position", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("turn_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("in_jail", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column(
            "is_bankrupt", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
        sa.Column(
            "created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
        ),
        sa.UniqueConstraint("game_id", "turn_order", name="uq_player_turn_order"),
    )

    op.create_table(
        "property",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "game_id", sa.Integer(), sa.ForeignKey("game.id"), nullable=False
        ),
        sa.Column("board_position", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.Column("color_group", color_group, nullable=False),
        sa.Column("price", sa.Numeric(10, 2), nullable=False),
        sa.Column("rent_base", sa.Numeric(10, 2), nullable=False),
        sa.Column("house_cost", sa.Numeric(10, 2), nullable=True),
        sa.Column("houses", sa.Integer(), nullable=False, server_default="0"),
        sa.Column(
            "is_mortgaged", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
        sa.Column(
            "owner_id", sa.Integer(), sa.ForeignKey("player.id"), nullable=True
        ),
        sa.UniqueConstraint(
            "game_id", "board_position", name="uq_property_board_position"
        ),
    )


def downgrade() -> None:
    op.drop_table("property")
    op.drop_table("player")
    op.drop_index("ix_game_join_code", table_name="game")
    op.drop_table("game")
