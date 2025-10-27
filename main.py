from models import RushHourPuzzle
from search import BFS
import time

if __name__ == '__main__':

    # Modeling the state
    puzzle = RushHourPuzzle()
    puzzle.setVehicles('1.csv')
    puzzle.setBoard(puzzle.vehicles, puzzle.walls)

    # Start the timer
    start_time = time.time()

    # Searching for a solution
    solution_node = BFS(puzzle)
    if solution_node:
        print('\nsolution found!')
        # Backtrack to get the solution path
        path = []
        current = solution_node
        while current:
            path.append(current)
            current = current.parent
        path.reverse()

        for step in path:
            if step.action:
                print(f'move vehicle {step.action[0]} {step.action[1]}')
            for row in step.state:
                print(' '.join(row))
            print()
        
        print(f'solution length: {len(path) - 1} moves')

    else:
        print('no solution found')

    end_time = time.time()
    print(f'time taken: {end_time - start_time: .2f} seconds\n')