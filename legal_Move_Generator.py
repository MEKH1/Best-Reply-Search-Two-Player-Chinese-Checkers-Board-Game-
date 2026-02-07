def generate_coordinates(height, start_x, start_y, direction):
    coordinates = set()  # Use a set to  avoid duplicates

    for i in range(height): # rows in the trinagle 
        for j in range(i + 1):
            #print("i,j",i,j)
            x = start_x + direction * j
            y = start_y - direction * i
            #print("X,y",x,y)
            coordinates.add((x, y))

    return coordinates

# Generate coordinates for both triangles
top____triangle = generate_coordinates(10, -3, 6, 1) 
bottom_triangle = generate_coordinates(10, 3, -6, -1)

# Combine the coordinates from both triangles {Set union}
board_coordinates = top____triangle | bottom_triangle  
board_coordinates = list(board_coordinates)



# in case of two players the intial state
Inital_state= {"A": [(3, -5), (3, -4), (2, -5), (2, -4), (1, -4)],
                "B": [(-3, 5), (-3, 4), (-2, 5), (-2, 4), (-1, 4)]}


#random state 
current_state= {"A": [(3, -5), (3, -4), (2, -5), (2, -4), (1, -4)],
                "B": [(1,1), (2, 1), (-2, 5), (-1, 4), (-1, 3),(-2,3)]}

#print(current_state["B"])
goal_state=     {"A": [(-3, 6),(-3, 5), (-3, 4), (-2, 5), (-2, 4), (-1, 4)],
                 "B": [(3, -6),(3, -5), (3, -4), (2, -5), (2, -4), (1, -4)]}

Inital_state  =  {"A": [(3, -5), (3, -4), (2, -5), (2, -4), (1, -4)],
                "B": [(2, 3), (3, 2), (1, 3), (2, 2), (3, 1)],
                "C": [(-5, 3), (-5, 2), (-4, 3), (-4, 2), (-4, 1)]}

goal_state  =  {"A": [(-3, 6),(-3, 5), (-3, 4), (-2, 5), (-2, 4), (-1, 4)],
                "B": [(-3, -3),(-3, -2), (-2, -3), (-3, -1), (-2, -2), (-1, -3)],
                "C": [(6, -3),(5, -3), (5, -2), (4, -1), (4, -2), (4, -3)]}


def simple_move(current_pose,board_coordinates,current_state,goal_state, stone = None):
    valid=[]
    x, y = current_pose

    # all possible simple moves
    possible_moves = {
        'left': (-1, 0),
        'right': (1, 0),
        'up_right': (0, 1),
        'down_left': (0, -1),
        'up_left': (-1, 1),
        'down_right': (1, -1)
    }

    if current_pose not in goal_state[stone] :
        # Filter and return only the moves that are within the board_coordinates
        for direction, (dx, dy) in possible_moves.items():
            first_move = (x + dx, y + dy)
            if first_move in board_coordinates and first_move not in current_state["B"] and first_move not in current_state["A"] and first_move not in current_state["C"]:
                valid.append({"Simple Move":[current_pose,first_move]})
            elif first_move in board_coordinates and ((first_move in current_state["B"]) or (first_move in current_state["C"]) or first_move in current_state["A"]) and first_move  in goal_state[stone] and first_move not in current_state[stone]:
                valid.append({"Simple Move":[current_pose,first_move]})

    return valid

def simple_move_2P(current_pose,board_coordinates,current_state,goal_state, stone = None):
    valid=[]
    x, y = current_pose

    # all possible simple moves
    possible_moves = {
        'left': (-1, 0),
        'right': (1, 0),
        'up_right': (0, 1),
        'down_left': (0, -1),
        'up_left': (-1, 1),
        'down_right': (1, -1)
    }

    if current_pose not in goal_state[stone]:
        # Filter and return only the moves that are within the board_coordinates
        for direction, (dx, dy) in possible_moves.items():
            first_move = (x + dx, y + dy)
            if first_move in board_coordinates and first_move not in current_state["B"] and first_move not in current_state["A"]:
                valid.append({"Simple Move":[current_pose,first_move]})
            if first_move in board_coordinates and (first_move in current_state["B"] or first_move in current_state["A"]  ) and first_move  in goal_state[stone] and first_move not in current_state[stone]:
                valid.append({"Simple Move":[current_pose,first_move]})


    return valid



def chain_hop_move_2P(current_pose, board_coordinates,current_state, goal_state, stone = None, path=None, visited=None,valid = None):
    if path is None:
        path = [current_pose]
    if visited is None:
        visited = set([current_pose])
    if valid is None:
        valid = []

    
    x, y = current_pose
    possible_moves = {
        'left': (-1, 0),
        'right': (1, 0),
        'up_right': (0, 1),
        'down_left': (0, -1),
        'up_left': (-1, 1), 
        'down_right': (1, -1)
    }
    
    if current_pose not in goal_state[stone]:
        for direction, (dx, dy) in possible_moves.items():
            first_move = (x + dx, y + dy)
            if first_move in board_coordinates and (first_move in current_state["B"] or first_move in current_state["A"] ):
                #print("first_move is occupied",first_move)
                hop_move = (first_move[0] + dx, first_move[1] + dy)
                #print("hop_move",hop_move)
                if hop_move in board_coordinates and hop_move not in current_state["B"] and hop_move not in current_state["A"]  and hop_move not in visited or (hop_move in board_coordinates and ((hop_move in current_state["B"] or hop_move in current_state["A"]) and hop_move  in goal_state[stone] )and               hop_move not in current_state[stone] and hop_move not in visited):

                    # Update the path and visited sets
                    new_path = path + [hop_move]
                    #print("newpath",new_path)
                    #valid.append(new_path)
                    new_visited = visited.copy()
                    #print("new_visited",new_visited)
                    new_visited.add(hop_move)
                    #print("new_visited_updated",new_visited)
                    if len(new_path) == 2:
                        valid.append({"Single hop": new_path})
                    elif len(new_path) > 2:
                        valid.append({"Chain hop": new_path})
                    # Recursively check for more hops
                    chain_hop_move_2P(hop_move, board_coordinates,current_state,goal_state,stone ,new_path, new_visited,valid)
    #print(valid)
    return valid



def chain_hop_move(current_pose, board_coordinates,current_state, goal_state, stone = None, path=None, visited=None,valid = None):
    if path is None:
        path = [current_pose]
    if visited is None:
        visited = set([current_pose])
    if valid is None:
        valid = []

    
    x, y = current_pose
    possible_moves = {
        'left': (-1, 0),
        'right': (1, 0),
        'up_right': (0, 1),
        'down_left': (0, -1),
        'up_left': (-1, 1), 
        'down_right': (1, -1)
    }
    
    if current_pose not in goal_state[stone]:
        for direction, (dx, dy) in possible_moves.items():
            first_move = (x + dx, y + dy)
            if first_move in board_coordinates and (first_move in current_state["B"] or first_move in current_state["A"] or first_move in current_state["C"]):
                #print("first_move is occupied",first_move)
                hop_move = (first_move[0] + dx, first_move[1] + dy)
                #print("hop_move",hop_move)
                if hop_move in board_coordinates and hop_move not in current_state["B"] and hop_move not in current_state["A"] and hop_move not in current_state["C"] and hop_move not in visited or (hop_move in board_coordinates and ((hop_move in current_state["B"] or hop_move in current_state["C"] or hop_move in current_state["A"]) and hop_move  in goal_state[stone] ) and hop_move not in current_state[stone]  and hop_move not in visited):

                    # Update the path and visited sets
                    new_path = path + [hop_move]
                    #print("newpath",new_path)
                    #valid.append(new_path)
                    new_visited = visited.copy()
                    #print("new_visited",new_visited)
                    new_visited.add(hop_move)
                    #print("new_visited_updated",new_visited)
                    if len(new_path) == 2:
                        valid.append({"Single hop": new_path})
                    elif len(new_path) > 2:
                        valid.append({"Chain hop": new_path})
                    # Recursively check for more hops
                    chain_hop_move(hop_move, board_coordinates,current_state,goal_state,stone ,new_path, new_visited,valid)
    #print(valid)
    return valid


