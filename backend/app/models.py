import enum
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class GameStatus(str, enum.Enum):
    WAITING = "waiting"
    IN_PROGRESS = "in_progress"
    FINISHED = "finished"


class ColorGroup(str, enum.Enum):
    BROWN = "brown"
    LIGHT_BLUE = "light_blue"
    PINK = "pink"
    ORANGE = "orange"
    RED = "red"
    YELLOW = "yellow"
    GREEN = "green"
    DARK_BLUE = "dark_blue"
    RAILROAD = "railroad"
    UTILITY = "utility"


class DiceRoll(Base):
    __tablename__ = "dice_roll"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    player_id: Mapped[int] = mapped_column(Integer, ForeignKey("player.id"))
    result: Mapped[int] = mapped_column(Integer)
    next_game_status: Mapped[int] = mapped_column(Integer, ForeignKey("gamestate.id"))

    __table_args__ = (
        CheckConstraint("result >= 1 AND result <= 6", name="ck_dice_roll_range"),
    )


class GameState(Base):
    __tablename__ = "gamestate"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    game_id: Mapped[int] = mapped_column(ForeignKey("game.id"), nullable=False)
    current_turn_player_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    player_states: Mapped[list["PlayerGameState"]] = relationship(
        "PlayerGameState",
        back_populates="gamestate",
        foreign_keys="PlayerGameState.game_state_id",
        cascade="all, delete-orphan",
    )

class PlayerGameState(Base):
    __tablename__ = "playergamestate"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    game_state_id: Mapped[int] = mapped_column(ForeignKey("gamestate.id"), nullable=False)
    player_id: Mapped[int] = mapped_column(ForeignKey("player.id"), nullable=False)
    balance: Mapped[float] = mapped_column(Numeric(10, 2), default=1500.00)
    position: Mapped[int] = mapped_column(Integer, default=0)  # board tile 0-39
    in_jail: Mapped[bool] = mapped_column(Boolean, default=False)
    is_bankrupt: Mapped[bool] = mapped_column(Boolean, default=False)
    game: Mapped["GameState"] = relationship(
        "GameState", back_populates="player_states", foreign_keys=[game_state_id]
    )



class Game(Base):
    __tablename__ = "game"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    join_code: Mapped[str] = mapped_column(String(8), unique=True, index=True)
    status: Mapped[GameStatus] = mapped_column(
        Enum(GameStatus, name="gamestatus"), default=GameStatus.WAITING
    )
    # No DB-level FK here on purpose: SQLite can't ALTER TABLE ADD CONSTRAINT,
    # which is what would be needed to resolve the Game<->Player circular
    # reference after both tables exist. Enforced at the application layer
    # instead; the ORM relationship below still works via primaryjoin.

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    created_by: Mapped[int] = mapped_column(ForeignKey("player.id"), nullable=False)

    players: Mapped[list["Player"]] = relationship(
        "Player",
        back_populates="game",
        foreign_keys="Player.game_id",
        cascade="all, delete-orphan",
    )


class Player(Base):
    __tablename__ = "player"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    game_id: Mapped[int] = mapped_column(ForeignKey("game.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(50), nullable=False)


    turn_order: Mapped[int] = mapped_column(Integer, default=0)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    game: Mapped["Game"] = relationship(
        "Game", back_populates="players", foreign_keys=[game_id]
    )
    properties: Mapped[list["Property"]] = relationship(
        "Property", back_populates="owner"
    )

    __table_args__ = (UniqueConstraint("game_id", "turn_order", name="uq_player_turn_order"),)


class Property(Base):
    __tablename__ = "property"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    game_id: Mapped[int] = mapped_column(ForeignKey("game.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False)
    board_position: Mapped[int] = mapped_column(Integer, nullable=False)  # 0-39
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    color_group: Mapped[ColorGroup] = mapped_column(Enum(ColorGroup, name="color_group"))
    price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    rent_base: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    house_cost: Mapped[float | None] = mapped_column(Numeric(10, 2), nullable=True)
    houses: Mapped[int] = mapped_column(Integer, default=0)  # 0-4, 5 = hotel
    is_mortgaged: Mapped[bool] = mapped_column(Boolean, default=False)
    owner_id: Mapped[int | None] = mapped_column(ForeignKey("player.id"), nullable=True)
    owner: Mapped["Player | None"] = relationship("Player", back_populates="properties")

    __table_args__ = (
        UniqueConstraint("game_id", "board_position", name="uq_property_board_position"),
    )


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
