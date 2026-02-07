# Two-Player Chinese Checkers Board Game 
## AI (Best Reply Search / Minimax Variant)

## Overview
This project implements an AI engine for a two-player chinese checkers board game. The system models board coordinates, generates legal moves, evaluates board states, and selects optimal moves using a Best reply Search (BRS) algorithm with alpha-beta pruning.

The approach currently supports:
- Move generation (simple moves and chain hops)
- Board state evaluation using heuristic scoring
- Turn-based gameplay simulation
- Human vs AI 
- Graph representation using networkx

## Chinese Checkers – Game Explanation with Legal Moves

In the two-player version, the game is played between Player A and Player B on a star-shaped or triangular hexagonal board. 
1. Objective of the Game
- Each player: 
    - Starts with all pegs in their home corner (starting area).
    - Must move all pegs into the opposite corner (goal area).
    - The first player to place all pegs inside the opponent’s starting corner wins.
    - Players take turns alternating (Player A → Player B → Player A → ...).

2. Board Movement Basics
- The board is based on a hexagonal grid, meaning each space has up to six adjacent neighbors.
- A peg can move in any of these six directions if the move follows legal move rules.

3. Legal Moves

There are four types of legal moves in the two-player game.

A. Simple Move
- A peg moves to a directly adjacent empty space.

B. Simple Hop
- A peg can jump over another peg (any player’s peg) in an adjacent space.
- The space directly behind that peg must be empty.

C. Hop Chain (Multiple Hops)
- A peg can perform several hops in one turn.
- Rules:
    - After performing one hop, if another hop is possible from the new position, it can continue.
    - The peg must land on a different space than it started.
    - The entire sequence counts as one move.
    - You cannot combine a simple move with hopping.

D. Swap Rule (Special Rule)
- This rule applies only inside the moving player’s goal area.
- Rules:
    - If a player moves a peg into their goal area and the target space contains an opponent peg:
    - The space is treated as empty for movement.
    - After landing, the two pegs exchange positions.


### `legal_Move_Generator.py`
This contains the logic behind generating all possible legal moves for all pegs in the corresponding board state for each player 

### `playEngine2Players.py`
This code implements an artificial intelligence agent for a two-player (Chinese-checkers) board game. It first builds the game board as a graph, then defines the initial, home, and goal positions for each player. The program generates all legal moves for the players through the `legal_Move_Generator.py`, and updates or reverts the board state accordingly. It evaluates board positions using a heuristic function that considers distance to goal, number of pieces in goal or home areas, movement patterns, and positional penalties. Using these evaluations, the AI selects the best move through a recursive Best-reply Search (BRS) algorithm with alpha-beta pruning, allowing efficient exploration of future game states. The code also supports interactive gameplay by integrating `backend.py` and and a frontend interface, where a human player can enter moves while the AI calculates its optimal response.


## Install Dependencies (Using Virtual Environment)
```bash
cd project_folder
python3.11 -m venv venv
source venv/bin/activate     # or venv\Scripts\activate on Windows
pip install --upgrade pip
pip install -r requirements.txt
```

## Start the Application

- To start the backend server using **Uvicorn**, run:
```bash
uvicorn filename:app --reload
```
- You should see something similar to:
- Uvicorn running on http://127.0.0.1:8000

### Open the Application

- Open your browser and go to:
- http://127.0.0.1:8000

### Stop the Server
- Press -> CTRL + C



## References

[1] M. Schadd and M. Winands, *Best Reply Search for Multiplayer Games*,  
IEEE Transactions on Computational Intelligence and AI in Games, vol. 3, pp. 57–66, 2011.  
DOI: https://doi.org/10.1109/TCIAIG.2011.2107323
