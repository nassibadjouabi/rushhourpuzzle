from collections import deque
from copy import deepcopy
from models import Node
import heapq
import itertools



def board_to_tuple(board):
    return tuple(tuple(row) for row in board)

def applyMove(board, vheicle_id, direction):
    board = deepcopy(board)
    height = len(board)
    width = len(board[0])

    positions = [(i, j) for i in range(height) for j in range(width) if board[i][j] == vheicle_id]

    for(i, j) in positions:
        board[i][j] = ' '

    if direction == 'Left':
        positions = [(i, j - 1) for (i, j) in positions]
    elif direction == 'Right':
        positions = [(i, j + 1) for (i, j) in positions]
    elif direction == 'Up':
        positions = [(i - 1, j) for (i, j) in positions]
    elif direction == 'Down':
        positions = [(i + 1, j) for (i, j) in positions]

    for(i, j) in positions:
        board[i][j] = vheicle_id

    return board

def find_vehicle_positions(board, vid):
    positions = []
    height = len(board)
    width = len(board[0])
    for i in range(height):
        for j in range(width):
            if board[i][j] == vid:
                positions.append((i, j))
    return positions

def clearance_cost(board, vid, visited=None):
    if visited is None:
        visited = set()
    if vid in visited:
        return 0
    visited.add(vid)

    positions = find_vehicle_positions(board, vid)
    if not positions:
        return 0

    xs = {p[0] for p in positions}
    ys = {p[1] for p in positions}
    height = len(board)
    width = len(board[0])

    if len(xs) == 1:
        orientation = 'H'
    else:
        orientation = 'V'

    def try_direction(dx, dy):
        block_chain = set()
        for (i, j) in positions:
            ni = i + dx
            nj = j + dy
            if 0 <= ni < height and 0 <= nj < width:
                if board[ni][nj] != ' ' and board[ni][nj] != vid:
                    block_chain.add(board[ni][nj])
            else:
                return float('inf')

        cost = 1
        for b in block_chain:
            cost += clearance_cost(board, b, visited)
        return cost

    if orientation == 'H':
        return min(try_direction(0, -1), try_direction(0, +1))
    else:
        return min(try_direction(-1, 0), try_direction(+1, 0))

# distance from red vehicle to the goal
def h_distance(node):
    board = node.state
    width = len(board[0])

    red_row = None
    red_col_end = None

    if red_row is None or red_col_end is None:
        return 0

    return width - 1 - red_col_end

# distance from red vehicle to the goal + number of blocking vehicles
def h_distance_plus_blockers(node):
    board = node.state
    width = len(board[0])

    red_row = None
    red_col_end = None

    if red_row is None or red_col_end is None:
        return 0
    
    distance = (width - 1) - red_col_end
    blocking = set()
    for j in range(red_col_end + 1, width):
        cell = board[red_row][j]
        if cell != ' ':
            blocking.add(cell)

    return distance + len(blocking)

# distance from red vehicle to the goal + recursive clearance cost of blocking vehicles
def h_blocking_recursive(node):
    board = node.state
    height = len(board)
    width = len(board[0])

    red_row = None
    red_col_end = None

    for i in range(height):
        for j in range(width):
            if board[i][j] == 'X':
                red_row = i
                red_col_end = j

    if red_row is None:
        return 0

    D = (width - 1) - red_col_end

    blockers = set()
    for j in range(red_col_end + 1, width):
        cell = board[red_row][j]
        if cell != ' ':
            blockers.add(cell)

    total_clearance = 0
    for b in blockers:
        total_clearance += clearance_cost(board, b)

    return D + total_clearance

heurstic = h_blocking_recursive

def BFS(start_puzzle):
    start_node = deepcopy(Node(state=start_puzzle.board, parent=None, action=None))

    if start_puzzle.isGoal():
        return start_node
    
    Open = deque([start_node])
    Closed = list()

    while Open:
        current = Open.popleft()
        Closed.append(current.state)

        possible_moves = start_puzzle.successorFunction(current.state)

        for move in possible_moves:
            vheicle_id, direction = move
            new_board = deepcopy(current.state)
            new_board = applyMove(new_board, vheicle_id, direction)

            child_node = Node(new_board, current, move)

            new_puzzle = deepcopy(start_puzzle)
            new_puzzle.board = new_board
            if new_puzzle.isGoal():
                return child_node
            
            t = board_to_tuple(new_board)
            if t not in Closed and not any(board_to_tuple(n.state) == t for n in Open):
                Open.append(child_node)

    return None

def AStar(start_puzzle, heuristic_choice=1):
    # Select heuristic based on user choice
    if heuristic_choice == 1:
        heuristic = h_distance
    elif heuristic_choice == 2:
        heuristic = h_distance_plus_blockers
    else:
        heuristic = h_blocking_recursive

    start_node = deepcopy(Node(state=start_puzzle.board, parent=None, action=None))
    start_node.g = 0
    start_node.f = start_node.g + heuristic(start_node)

    if start_puzzle.isGoal():
        return start_node

    counter = itertools.count()
    open_heap = []
    heapq.heappush(open_heap, (start_node.f, next(counter), start_node))

    g_scores = {board_to_tuple(start_node.state): 0}
    closed = set()

    while open_heap:
        _, _, current = heapq.heappop(open_heap)
        current_board_t = board_to_tuple(current.state)

        if current_board_t in closed:
            continue
        closed.add(current_board_t)

        temp_puzzle = deepcopy(start_puzzle)
        temp_puzzle.board = current.state
        if temp_puzzle.isGoal():
            return current

        possible_moves = start_puzzle.successorFunction(current.state)
        for move in possible_moves:
            vehicle_id, direction = move
            new_board = deepcopy(current.state)
            new_board = applyMove(new_board, vehicle_id, direction)

            child = Node(new_board, current, move)
            tentative_g = current.g + 1

            new_board_t = board_to_tuple(new_board)
            if new_board_t in closed:
                continue

            prev_best_g = g_scores.get(new_board_t, float('inf'))
            if tentative_g < prev_best_g:
                child.g = tentative_g
                child.f = tentative_g + heuristic(child)
                g_scores[new_board_t] = tentative_g
                heapq.heappush(open_heap, (child.f, next(counter), child))

    return None
