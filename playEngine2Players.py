import sys
import math
import networkx as nx
from legal_Move_Generator import generate_coordinates, simple_move_2P, chain_hop_move_2P 
import copy

top____triangle = generate_coordinates(10, -3, 6, 1) 
bottom_triangle = generate_coordinates(10, 3, -6, -1)

# Combine the coordinates from both triangles {Set union}
board_coordinates = top____triangle | bottom_triangle



home_state  =  {"A": [(3, -5), (3, -4), (2, -5), (2, -4), (1, -4)],
                "B": [(-3, 5), (-3, 4), (-2, 5), (-2, 4), (-1, 4)]}

goal_state  =  {"A": [(-3, 6),(-3, 5), (-3, 4), (-2, 5), (-2, 4), (-1, 4)],
                "B": [(3, -6),(3, -5), (3, -4), (2, -5), (2, -4), (1, -4)]}


players = ['A', 'B']



DEPTH = 2
# create the graph
def hexagonal_neighbors(node):
    """
    For a given node, return the list of neighbors in a hexagonal lattice.
    In a hexagonal lattice, a node can have at most 6 neighbors.
    """
    x, y = node
    # Define the six possible neighbors in a hexagonal lattice
    neighbor_positions = [(x, y + 1), (x, y - 1), (x + 1, y), (x - 1, y),
                          (x + 1, y - 1), (x - 1, y + 1)]
    return neighbor_positions

def calculate_distance(graph, point1, point2):
    return nx.shortest_path_length(graph, point1, point2)

def create_graph(board_coordinates):
    H = nx.Graph()

    # Add nodes with the coordinates as node labels
    for coord in board_coordinates:
        H.add_node(coord, pos=coord)

    # Add edges between nodes only if they are hexagonal neighbors
    for node in H.nodes:
        for neighbor in hexagonal_neighbors(node):
            if neighbor in H.nodes:
                H.add_edge(node, neighbor)
    return H

BOARD_GRID = create_graph(board_coordinates)
def parse_input_to_list_of_tuples(input_string):
    # Removing spaces and splitting the string into individual tuple strings
    tuple_strings = input_string.replace(" ", "").split("),(")

    # Processing each tuple string
    tuples = []
    for t_str in tuple_strings:
        # Removing any leading or trailing parentheses
        t_str = t_str.strip("()")
        # Splitting the string into elements and converting them to integers
        elements = tuple(map(int, t_str.split(",")))
        tuples.append(elements)
    
    return tuples

def returnMovesfor2Players(current_state):
    # Players
    # Variable to track if the goal is achieved
    goal_achieved = False
    #print("current_state",current_state)
    # Game loop
    while not goal_achieved:            
        current_player = "A"
        is_MAX= True
        all_legal_Move = generate_All_valid_moves(current_state,board_coordinates,current_player)
        #print("all_legal_Move",all_legal_Move)
        best_score,best_move= BRS(DEPTH, current_player, players, current_state, board_coordinates,is_MAX,alpha=float('-inf'), beta=float('inf'),turnMultiplier=1)

        #best_score,best_move = minimax_ALPHA_BETA(DEPTH, current_player, players, current_state, board_coordinates, is_MAX)
        best_action = [list(tup) for tup in best_move]

        return best_action

def turn_selection(current_player_index, board_coordinates , current_state):
    # Players
    # Variable to track if the goal is achieved
    goal_achieved = False
    orginal_state=None
    #print("current_state",current_state)
    # Game loop
    while not goal_achieved:            
        current_player = players[current_player_index]
        print(f"Player {current_player}'s turn.")
        if current_player == "A":
            is_MAX= True
        else:
            is_MAX= False
        all_legal_Move = generate_All_valid_moves(current_state,board_coordinates,current_player)
        print("all_legal_Move",all_legal_Move)
      
        if current_player == "A":
            best_score,best_move  = BRS(DEPTH, current_player, players, current_state, board_coordinates,is_MAX,alpha=float('-inf'), beta=float('inf'),org_state=None)
            print("minimax",best_score,best_move)

        else:
            user_input = input("Enter a list of tuples (e.g., '(-3, 5), (-3, 3)'): ")
            best_move = parse_input_to_list_of_tuples(user_input)
            print("USER",best_move)
     
        current_state,_,_,_,_ = update_board_state(best_move,current_state,current_player)

        
        # Check if the goal is achieved
        if check_goal_condition(current_state,players)[0]:
            goal_achieved = True
            print(f"Player {check_goal_condition(current_state,players)[1]} achieved the goal!")
            break
            
        # Move to the previous player (counter-clockwise)
        current_player_index = (current_player_index - 1) % len(players)

    # Make recursive call only if the goal is not achieved
    if not goal_achieved:
        turn_selection(current_player_index, board_coordinates, current_state)

def check_goal_condition(current_state, players):

    for player in players:
        if set(current_state[player]).issubset(set(goal_state[player])):
            return True, player

    return False, None



def generate_All_valid_moves(current_state,board_coordinates,stone):
    all_valid_moves=[]
    for pose in current_state[stone]:
        all_valid_moves.extend(chain_hop_move_2P(pose, board_coordinates, current_state, goal_state, stone) + simple_move_2P(pose, board_coordinates, current_state, goal_state, stone))
    return all_valid_moves


def undo_update_board_state(chosen_move, current_state, stone,swap=True, move1=None, move2=None, opponent=None):
    # Revert the move by swapping the new position with the original position
    if swap==True:
        current_state[stone].index(move2) 
        current_state[stone][current_state[stone].index(move2)] = move1

       
        current_state[opponent].index(move1) 
        current_state[opponent][ current_state[opponent].index(move1)] = move2
    else:    
        new_position = chosen_move[-1]
        original_position = chosen_move[0]
        current_state[stone].index(new_position) 
        current_state[stone][current_state[stone].index(new_position)] = original_position
    
    
    
    return current_state

def update_board_state(chosen_move,current_state,stone):
    swap=False
    opponent = []
    opponent= players + opponent
    opponent.remove(stone)
  
    if (chosen_move[-1] in goal_state[stone]) and (chosen_move[-1] not in current_state[stone]) and (chosen_move[-1] in current_state[opponent[0]]):
        current_state[stone].index(chosen_move[0]) 
        current_state[stone][current_state[stone].index(chosen_move[0])] = chosen_move[-1]

       
        current_state[opponent[0]].index(chosen_move[-1]) 
        current_state[opponent[0]][ current_state[opponent[0]].index(chosen_move[-1])] = chosen_move[0]
        swap=True
        return current_state,swap, chosen_move[0],chosen_move[-1], opponent[0]


    elif chosen_move[-1] not in current_state[stone]: 
        current_state[stone].index(chosen_move[0]) 
        current_state[stone][current_state[stone].index(chosen_move[0])] = chosen_move[-1]
        return current_state,swap, None, None, None



def chebyshev_distance(coord1, coord2):
    x1, y1 = coord1
    x2, y2 = coord2
    return max(abs(x1 - x2), abs(y1 - y2))

def euclidean_distance(point1, point2):
    return math.sqrt((point2[0] - point1[0])**2 + (point2[1] - point1[1])**2)


def find_continuous_neighbors(possible_state, stone):
    """Return continuous neighbor chains from the coordinates."""
    # Directions dictionary
    directions = {
        'left': (-1, 0),
        'right': (1, 0),
        'up_right': (0, 1),
        'down_left': (0, -1),
        'up_left': (-1, 1),
        'down_right': (1, -1)
    }
    continuous_chains = []
    continuous_Pattern_chains =[]
    
    current_chain = [possible_state[stone][0]]  # Start with the first coordinate
    current_Pattern_chains = []
    for i in range(1, len(possible_state[stone])):
        coord1 = possible_state[stone][i - 1]
        coord2 = possible_state[stone][i]
        x_diff = coord2[0] - coord1[0]
        y_diff = coord2[1] - coord1[1]

        if (x_diff, y_diff) in directions.values():
            current_chain.append(coord2)  # Add to current chain
            current_Pattern_chains.append((x_diff, y_diff))
        else:
            continuous_chains.append(current_chain)  # Save current chain
            if len(current_Pattern_chains)!= 0:
                continuous_Pattern_chains.append(current_Pattern_chains)
            current_chain = [coord2]  # Start a new chain
            current_Pattern_chains=[]
    continuous_chains.append(current_chain)  # Add the last chain
    if len(current_Pattern_chains)!= 0:
        continuous_Pattern_chains.append(current_Pattern_chains)
    # If there's only one chain, it means there was no discontinuity
    if len(continuous_chains) == 1:
        return continuous_chains[0],continuous_Pattern_chains[0]
    return continuous_chains, continuous_Pattern_chains 

def count_zigzag_pattern(matrix, stone):
    count = 0
    if stone == "A":
      pattern1= [(0, 1), (-1, 1)] 
      pattern2= [(-1, 1), (0, 1)]
      startpattern=(0, 1)
    elif stone =="B":
      pattern1= [(0, -1), (1, -1)] 
      pattern2= [(1, -1), (0, -1)]
      startpattern=(0, -1)

    # Determine if the matrix is 1D or 2D
    is_1D = all(isinstance(i, tuple) for i in matrix)
    if not is_1D:
        for m in matrix:
            pattern = pattern1 if m[0] == startpattern else pattern2
            for i in range(len(m) - len(pattern) + 1):
                if m[i:i+len(pattern)] == pattern or  m[i:i+len(pattern)] == pattern[0]:
                    count += 1

        return 0

    else:
    # Determine the pattern to check based on the first element
      pattern = pattern1 if matrix[0] == startpattern else pattern2

    # Count occurrences of the pattern
      for i in range(len(matrix) - len(pattern) + 1):
          if matrix[i:i+len(pattern)] == pattern or  matrix[i:i+len(pattern)] == pattern[0]:
              count += 1

      return count * 5
    
def find_which_player_to_evaluate(possible_state, move):
    for stone, moves in possible_state.items():
        if move in moves:
            return stone
        
def check_for_same_LEVEL(move,stone):
    if  min([chebyshev_distance(move[0], goal_point) for goal_point in goal_state[stone]]) <= min([chebyshev_distance(move[-1], goal_point) for goal_point in goal_state[stone]]):
        return True
    else:
        return False

def evaluate_board_state(possible_state, stone,org_state=None,possible_moves=None):
    
    pieces_in_goal_weight = 10  # Reward for each piece in the goal area
    pieces_in_home_weight = 100   # Penalize for each piece in the home area
    zigzag_pattern=0
    same_level_penalty = 0 
    stone1 = find_which_player_to_evaluate(possible_state, possible_moves[-1])

    total_distance = 0
    pieces_in_goal = 0
    pieces_in_home = 0
    pieces_still_in_the_board =0 
    total_euclidean_distance = 0
    total_distance_to_goal = 0
    zigzag_pattern=0
    still_at_Home=0
 
    if check_for_same_LEVEL(possible_moves,stone1):
        same_level_penalty=500
   

    for coordinate in possible_state[stone]:
        if coordinate in goal_state[stone]:
            pieces_in_goal += 1
        if coordinate in home_state[stone]:
            pieces_in_home += 1
        if coordinate not in home_state[stone] and coordinate not in goal_state[stone]:
            pieces_still_in_the_board+=1
       

        distance_to_goal = min([calculate_distance(BOARD_GRID, coordinate, goal_point) for goal_point in goal_state[stone] if goal_point not in org_state[stone]])
        distance_to_goal_euclidean_distance = min([euclidean_distance(coordinate, goal_point) for goal_point in goal_state[stone] if goal_point not in org_state[stone]])
        total_euclidean_distance += distance_to_goal_euclidean_distance
        total_distance_to_goal += distance_to_goal

        
    #print(total_distance_to_goal,total_euclidean_distance,total_distance)

    if len(find_continuous_neighbors(possible_state, stone)[1]) !=0:
        zigzag_pattern = count_zigzag_pattern(find_continuous_neighbors(possible_state, stone)[1], stone)
    # Calculate the score
    else: 
        zigzag_pattern=0
    
    if pieces_in_home == 1:
        still_at_Home=230
   

    score = (  + 7000  
               + (pieces_in_goal * pieces_in_goal_weight)
               + zigzag_pattern
               - (pieces_in_home_weight * pieces_in_home*200) 
               - total_euclidean_distance 
               - total_distance_to_goal * 2
               - pieces_still_in_the_board 
               - same_level_penalty
               - still_at_Home)
    
    return score

def BRS(depth, current_player, players, current_state, board_coordinates, MAX_PLAYER, alpha=float('-inf'), beta=float('inf'),possible_move=None,org_state=None,turnMultiplier=1):

    is_WIN = check_goal_condition(current_state,players)[0]
    
    if org_state is None:
        org_state=copy.deepcopy(current_state)
    if depth == 0 or is_WIN:
        return turnMultiplier*evaluate_board_state(current_state, current_player, org_state,possible_move), None
   
    current_player_index = players.index(current_player)
    next_player = players[(current_player_index + 1) % len(players)]
    best_move = None
    best_score = float('-inf')

    if MAX_PLAYER:
        for move in generate_All_valid_moves(current_state, board_coordinates, current_player):
            move_type = list(move.keys())[0]
            possible_move = move[move_type]
            new_state,swap,move1,move2,opponent = update_board_state(possible_move, current_state, current_player)
            score, _= BRS(depth - 1, next_player, players, new_state, board_coordinates, False, -beta, -alpha ,possible_move,turnMultiplier=-1)
            score=-score
            current_state = undo_update_board_state(possible_move,current_state,current_player,swap,move1,move2,opponent)

            if score > best_score:
                best_score = score
                best_move = move
                best_move  = best_move[list(best_move.keys())[0]]

            alpha = max(alpha, best_score)


            if alpha >= beta:
                break

        return best_score, best_move


    else:
        for move in generate_All_valid_moves(current_state, board_coordinates, current_player):
            move_type = list(move.keys())[0]
            possible_move = move[move_type]
            new_state,swap,move1,move2,opponent = update_board_state(possible_move, current_state, current_player)
            score, _= BRS(depth - 1, next_player, players, new_state, board_coordinates, True,  -beta, -alpha,possible_move,turnMultiplier=1)
            score=-score
            current_state = undo_update_board_state(possible_move,current_state,current_player,swap,move1,move2,opponent)

            if score > best_score:
                best_score = score
                best_move = move
                best_move  = best_move[list(best_move.keys())[0]]
                
            alpha = max(alpha, best_score)
            if alpha >= beta:
                break

        return best_score, best_move



#turn_selection(1, board_coordinates , current)
