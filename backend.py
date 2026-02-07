from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import copy

from playEngine2Players import (
    returnMovesfor2Players,
    generate_All_valid_moves,
    update_board_state,
    check_goal_condition,
    board_coordinates,
    home_state,
    goal_state
)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

INITIAL_STATE = copy.deepcopy(home_state)

game_state = copy.deepcopy(INITIAL_STATE)
players = ["A","B"]

class PlayerMove(BaseModel):
    player:str
    move:list


@app.get("/board")
def get_board():
    return list(board_coordinates)


@app.get("/state")
def get_state():
    return {"state": game_state}


@app.get("/zones")
def get_zones():
    return {"home":home_state, "goal":goal_state}
@app.post("/player_move")
def player_move(req: PlayerMove):

    global game_state

    move = [tuple(x) for x in req.move]

    legal = generate_All_valid_moves(
        game_state,
        board_coordinates,
        req.player
    )

    legal_paths = [list(m.values())[0] for m in legal]

    # ---------- Match chain hops ----------
    matching_move = None

    for path in legal_paths:
        if path[0] == move[0] and path[-1] == move[-1]:
            matching_move = path
            break

    if matching_move is None:
        raise HTTPException(400, "Illegal move. Try another legal move.")

    # ---------- Apply USER move ----------
    game_state, *_ = update_board_state(matching_move, game_state, req.player)

    #  Check USER win immediately
    win, winner = check_goal_condition(game_state, players)
    if win:
        return {
            "state": game_state,
            "winner": winner
        }

    # ---------- AI move ----------
    ai_move = returnMovesfor2Players(game_state)
    ai_move = [tuple(p) for p in ai_move]

    game_state, *_ = update_board_state(ai_move, game_state, "A")

    # ---------- Check AI win ----------
    win, winner = check_goal_condition(game_state, players)

    return {
        "state": game_state,
        "ai_move": ai_move,
        "winner": winner if win else None
    }


@app.post("/restart")
def restart():
    global game_state
    game_state = copy.deepcopy(INITIAL_STATE)
    return {"state": game_state}


app.mount("/static", StaticFiles(directory="frontend"), name="static")

@app.get("/")
def home():
    return FileResponse("frontend/index.html")
@app.post("/legal_moves")

def legal_moves(req: PlayerMove):

    stone = tuple(req.move[0])   # selected piece

    all_moves = generate_All_valid_moves(
        game_state,
        board_coordinates,
        req.player
    )

    # Only return moves starting from selected stone
    filtered = [
        list(m.values())[0]
        for m in all_moves
        if list(m.values())[0][0] == stone
    ]

    return filtered
