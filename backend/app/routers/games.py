from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
# from sqlalchemy import ForeignKey, select
import random
import string

from app.database import get_db
from app.models import Game, GameStatus, User, Player, GameState
from app.schemas import GameDetailOut, GameStatusOut, GameListOut, GameCreate, GameStateOut

router = APIRouter(prefix="/api/games", tags=["games"])


def _get_game_or_404(game_id: int, db: Session) -> Game:
    game = db.get(Game, game_id)
    if game is None:
        raise HTTPException(status_code=404, detail=f"Game {game_id} not found")
    return game


@router.get("/{game_id}/status", response_model=GameStatusOut)
def get_game_status(game_id: int, db: Session = Depends(get_db)) -> Game:
    """Lightweight check - just the game's status and whose turn it is."""
    return _get_game_or_404(game_id, db)

@router.get("/", response_model=list[GameListOut])
def list_games(
    status: GameStatus | None = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
) -> list[Game]:
    """List games, newest first. Optionally filter by status, e.g. ?status=in_progress."""
    query = db.query(Game)
    if status is not None:
        query = query.filter(Game.status == status)
    return (
        query.order_by(Game.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.get("/{game_id}", response_model=GameDetailOut)
def get_game(game_id: int, db: Session = Depends(get_db)) -> Game:
    """Fuller game state, including the players currently in it."""
    game = (
        db.query(Game)
        .options(joinedload(Game.players))
        .filter(Game.id == game_id)
        .first()
    )
    if game is None:
        raise HTTPException(status_code=404, detail=f"Game {game_id} not found")
    return game


def _generate_join_code(db: Session, length: int = 6) -> str:
    """Random uppercase alphanumeric code, re-rolled on the rare collision."""
    alphabet = string.ascii_uppercase + string.digits
    while True:
        code = "".join(random.choices(alphabet, k=length))
        if not db.query(Game).filter(Game.join_code == code).first():
            return code


@router.post("/", response_model=GameDetailOut, status_code=201)
def create_game(payload: GameCreate, db: Session = Depends(get_db)) -> Game:
    """Create a new game. Optionally pass user_ids to seat those accounts
        as players right away, in the order given; otherwise create an empty
        game and add players later."""
    # TODO md: Check for any maximum number of games started
    users_by_id: dict[int, User] = {}
    users = db.query(User).filter(User.id.in_(payload.user_ids)).all()
    users_by_id = {user.id: user for user in users}
    missing = [uid for uid in payload.user_ids if uid not in users_by_id]
    if missing:
        raise HTTPException(
            status_code=404, detail=f"User id(s) not found: {missing}"
        )

    game = Game(join_code=_generate_join_code(db), status=GameStatus.WAITING, created_by=payload.user_id)
    db.add(game)
    db.flush()

    for turn, (user_id, user) in enumerate(users_by_id.items()):
        player = Player(
            game_id=game.id,
            user_id=user_id,
            name=user.username,
            turn_order=turn,
        )
        db.add(player)
    db.commit()

    return (
        db.query(Game)
        .options(joinedload(Game.players))
        .filter(Game.id == game.id)
        .one()
    )

@router.post("/initialize/{game_id}", response_model=GameStateOut, status_code=201)
def initialize_game(game_id: int, db: Session = Depends(get_db)) -> GameState:
    # Create the first game state
    game = (
        db.query(Game)
        .options(joinedload(Game.players))
        .filter(Game.id == game_id)
        .first()
    )
    game_state = GameState(
        game_id=game_id,
        current_turn_player_id=game.players[0].id
    )
    db.add(game_state)
    db.commit()
    return (
        db.query(GameState)
        .options(joinedload(Game.players))
        .filter(GameState.id == game_state.id)
        .one()
    )

# @router.post("/join", response_model=GameDetailOut)
# def join_game(payload: JoinGameRequest, db: Session = Depends(get_db)) -> Game:
#     """Join an existing game using its join code. The game must still be
#     waiting for players, the user must not already be seated, and the
#     game must not be full."""
#     game = db.query(Game).filter(Game.join_code == payload.join_code.upper()).first()
#     if game is None:
#         raise HTTPException(status_code=404, detail="No game found with that join code")
#
#     if game.status != GameStatus.WAITING:
#         raise HTTPException(status_code=400, detail="This game has already started or finished")
#
#     user = db.get(User, payload.user_id)
#     if user is None:
#         raise HTTPException(status_code=404, detail=f"User {payload.user_id} not found")
#
#     existing_players = db.query(Player).filter(Player.game_id == game.id).all()
#
#     if any(p.user_id == user.id for p in existing_players):
#         raise HTTPException(status_code=400, detail="User is already in this game")
#
#     if len(existing_players) >= MAX_PLAYERS:
#         raise HTTPException(status_code=400, detail=f"Game is full (max {MAX_PLAYERS} players)")
#
#     db.add(
#         Player(
#             game_id=game.id,
#             user_id=user.id,
#             name=user.username,
#             turn_order=len(existing_players),
#         )
#     )
#     db.commit()
#
#     return (
#         db.query(Game)
#         .options(joinedload(Game.players))
#         .filter(Game.id == game.id)
#         .one()
#     )