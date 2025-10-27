class RushHourPuzzle:
    def __init__(self):
        self.boardheight = 0
        self.boardwidth = 0
        self.vehicles = []
        self.walls = []
        self.board = [[]]

    def setVehicles(self, csv_file):
        with open(csv_file, 'r') as file:
            lines = file.readlines()

            for line in lines:
                if line == lines[0]:
                    dimensions = line.strip().split(',')
                    self.boardheight = int(dimensions[0])
                    self.boardwidth = int(dimensions[1])
                else:
                    data = line.strip().split(',')
                    if data[0] == '#':
                        wall = {
                            'y' : data[1],
                            'x' : data[2]
                        }
                        self.walls.append(wall)
                    else:
                        vehicle = {
                            'id' : data[0],
                            'y' : data[1],
                            'x' : data[2],
                            'orientation' : data[3],
                            'length' : data[4]
                        }
                        self.vehicles.append(vehicle)

    def setBoard(self, vehicles, walls):
        # intialize empty board
        self.board = [[' ' for _ in range(self.boardwidth)] for _ in range(self.boardheight)]

        # place vehicles 
        for vehicle in vehicles:
            id = vehicle['id']
            x = int(vehicle['x'])
            y = int(vehicle['y'])
            length = int(vehicle['length'])
            orientation = vehicle['orientation']

            for i in range(length):
                if orientation == 'H':
                    self.board[x][y + i] = id
                elif orientation == 'V':
                    self.board[x + i][y] = id

        # place walls
        for wall in walls:
            x = int(wall['x'])
            y = int(wall['y'])
            self.board[x][y] = '#'

    def isGoal(self):
        exit_row = (self.boardheight // 2) - 1
        return(self.board[exit_row][self.boardwidth - 1] == 'X')

    def successorFunction(self, BoardState):
        possibleMoves = []
        seen = set()

        for i in range(self.boardheight):
            for j in range(self.boardwidth):
                current = BoardState[i][j]
                if current in (' ', '#') or current in seen:
                    continue
                seen.add(current)

                # store vehicle info
                vehicle_id = current
                vehicle = next((v for v in self.vehicles if v['id'] == vehicle_id), None)
                if vehicle is None:
                    continue

                orientation = vehicle['orientation']
                length = int(vehicle['length'])

                if orientation == 'H':
                    if j + length < self.boardwidth and BoardState[i][j + length] == ' ':
                        newMove = (vehicle_id, 'Right')
                        possibleMoves.append(newMove)
                    if j - 1 >= 0 and BoardState[i][j - 1] == ' ':
                        newMove = (vehicle_id, 'Left')
                        possibleMoves.append(newMove)
                elif orientation == 'V':
                    if i + length < self.boardheight and BoardState[i + length][j] == ' ':
                        newMove = (vehicle_id, 'Down')
                        possibleMoves.append(newMove)
                    if i - 1 >= 0 and BoardState[i - 1][j] == ' ':
                        newMove = (vehicle_id, 'Up')
                        possibleMoves.append(newMove)

        return possibleMoves

class Node:
    def __init__(self, state=None, parent=None, action=None):
        self.state = state
        self.parent = parent
        self.action = action
        self.g = 0
        self.f = 0

    def getPath(self):
        path = []
        current = self
        while current is not None:
            path.append(current.state)
            current = current.parent
        path.reverse()  
        return path

    def getSolution(self):
        actions = []
        current = self
        while current is not None:
            actions.append(current.action)
            current = current.parent
        actions.reverse()  
        return actions