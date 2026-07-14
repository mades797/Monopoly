from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from app.models import GameStatus, User

class GameStatusOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    join_code: str
    status: GameStatus
    current_turn_player_id: int | None


class PlayerSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    balance: float
    position: int
    in_jail: bool
    is_bankrupt: bool


class GameDetailOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    join_code: str
    status: GameStatus
    created_at: datetime


class GameListOut(BaseModel):
    """One row in the games list - kept lightweight since a list can be long."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    join_code: str
    status: GameStatus
    created_at: datetime


class GameCreate(BaseModel):
    """Request body for creating a game. Player names are optional -
    you can create an empty game and add players later instead."""

    user_ids: list[int] = Field(default_factory=list, max_length=8)
    user_id: int


class UserOut(BaseModel):
    """Public user representation - never includes hashed_password."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    is_active: bool
    created_at: datetime


class JoinGameRequest(BaseModel):
    """Request body for joining an existing game via its join code."""

    join_code: str
    user_id: int

class PlayerStateOut(BaseModel):
    balance: int
    position: int

class GameStateOut(BaseModel):
    player_states: list[PlayerStateOut]
