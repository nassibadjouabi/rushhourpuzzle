import pygame
import time
from models import RushHourPuzzle
from search import BFS, AStar
import sys
import  math
import random          

BG_COLOR = (10, 10, 15)  # solid dark color
BUTTON_COLOR = (40, 40, 70)
BUTTON_HOVER = (70, 70, 120)
TEXT_COLOR = (200, 200, 220)
TITLE_COLOR = (150, 180, 220)
PANEL_COLOR = (30, 30, 50)  # dark panel on the left
GRID_COLOR = (100, 100, 120)  # grid lines
HIGHLIGHT = (200, 200, 255) 
pygame.init()
screen = pygame.display.set_mode((1000, 700))
pygame.display.set_caption(" Rush Hour Puzzle Solver")
font = pygame.font.SysFont("poppins", 22)
title_font = pygame.font.SysFont("poppins", 70, bold=True)
button_font = pygame.font.Font(None, 40)
clock = pygame.time.Clock()
# === MENU BUTTONS ===
def draw_glow_rect(surface, rect, color, glow_size=8):
    """Draws a subtle glowing effect behind buttons"""
    glow = pygame.Surface((rect.width + glow_size*2, rect.height + glow_size*2), pygame.SRCALPHA)
    pygame.draw.rect(glow, (*color, 60), (glow_size, glow_size, rect.width, rect.height), border_radius=12)
    surface.blit(glow, (rect.x - glow_size, rect.y - glow_size))

particles = []



# Initialize particles
for _ in range(60):
    particles.append({'x': random.randint(0,1000),
                      'y': random.randint(0,700),
                      'size': random.randint(2,5),
                      'speed': random.uniform(0.2,1.0)})

def draw_background():
    # Fill solid dark color
    screen.fill((10, 10, 15))
    
    # Draw snow particles
    for p in particles:
        pygame.draw.circle(screen, (230,230,250), (int(p['x']), int(p['y'])), p['size'])
        p['y'] += p['speed']
        if p['y'] > 700:
            p['y'] = 0
            p['x'] = random.randint(0, 1000)
    # Draw particles
    for p in particles:
        pygame.draw.circle(screen, (180,200,255,100), (int(p['x']), int(p['y'])), p['size'])
        p['y'] += p['speed']
        if p['y'] > 700:
            p['y'] = 0
            p['x'] = random.randint(0,1000)

def draw_button(text, x, y, w, h, mouse_pos):
    """Modern rounded button with hover animation"""
    rect = pygame.Rect(x, y, w, h)
    is_hovered = rect.collidepoint(mouse_pos)
    color = BUTTON_HOVER if is_hovered else BUTTON_COLOR

    # Soft shadow
    shadow = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(shadow, (0, 0, 0, 25), shadow.get_rect(), border_radius=25)
    screen.blit(shadow, (x + 4, y + 4))

    # Button base
    pygame.draw.rect(screen, color, rect, border_radius=25)

    # Text
    text_surface = button_font.render(text, True, TEXT_COLOR)
    screen.blit(
        text_surface,
        (x + (w - text_surface.get_width()) / 2, y + (h - text_surface.get_height()) / 2)
    )

    return rect


def choose_algorithm():
    """Modern glowing animated menu"""
    clock = pygame.time.Clock()

    while True:
        mouse_pos = pygame.mouse.get_pos()
        draw_background()

        # 🌟 Animate glowing title
        t = pygame.time.get_ticks() / 1000
        glow = (math.sin(t * 2) + 1) / 2
        title_color = (
            int(150 + 80 * glow),
            int(160 + 60 * glow),
            int(255 * glow)
        )

        title = title_font.render("CHOOSE ALGORITHM", True, title_color)
        screen.blit(title, ((1000 - title.get_width()) / 2, 130 + math.sin(t) * 5))

        # ✨ Buttons
        bfs_btn = draw_button("Breadth-First Search (BFS)", 300, 370, 400, 65, mouse_pos)
        astar_btn = draw_button("A* Search (AStar)", 300, 470, 400, 65, mouse_pos)

        pygame.display.flip()

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if bfs_btn.collidepoint(mouse_pos):
                    return "bfs"
                elif astar_btn.collidepoint(mouse_pos):
                    return "astar"

        clock.tick(60)

def choose_heuristic():
    """Submenu for A* heuristic choice"""
    while True:
        screen.fill(BG_COLOR)
        mouse_pos = pygame.mouse.get_pos()

        title = title_font.render("Choose Heuristic", True, TITLE_COLOR)
        screen.blit(title, ((1000 - title.get_width()) / 2, 150))

        h1 = draw_button("Heuristic 1", 300, 320, 400, 70, mouse_pos)
        h2 = draw_button("Heuristic 2", 300, 430, 400, 70, mouse_pos)
        h3 = draw_button("Heuristic 3", 300, 540, 400, 70, mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if h1.collidepoint(event.pos):
                    return "h1"
                elif h2.collidepoint(event.pos):
                    return "h2"
                elif h3.collidepoint(event.pos):
                    return "h3"

        pygame.display.flip()
        clock.tick(60)


# === GET USER CHOICES ===
algorithm = choose_algorithm()
heuristic = None
if algorithm == "astar":
    heuristic = choose_heuristic()


# === LOAD PUZZLE ===
puzzle = RushHourPuzzle()
puzzle.setVehicles("boards/1.csv")   # make sure this file exists
puzzle.setBoard(puzzle.vehicles, puzzle.walls)

# === RUN CHOSEN ALGORITHM ===
print(f"Running {algorithm}...")

start_search_time = time.perf_counter()

if algorithm == "BFS":
    solution_node = BFS(puzzle)
else:
    solution_node = AStar(puzzle, heuristic)

end_search_time = time.perf_counter()
solution_time = end_search_time - start_search_time

print(f"✅ {algorithm} completed in {solution_time:.3f}s ({heuristic or 'no heuristic'})")

# === BUILD SOLUTION PATH ===
solution_path = []
solution_moves = []

if solution_node:
    current = solution_node
    while current:
        solution_path.append(current.state)
        if current.action:
            solution_moves.append(current.action)
        current = current.parent

    solution_path.reverse()
    solution_moves.reverse()
    cost = len(solution_path) - 1
else:
    print("❌ No solution found")
    solution_path = [puzzle.board]
    solution_moves = []
    cost = 0

# --- COLORS ---
color_map = {
    '#': (50, 50, 50),
    ' ': (40, 40, 45),
    'X': (255, 80, 80),
    'A': (150, 200, 190),
    'B': (90, 90, 90),
    'C': (150, 200, 190),
    'D': (150, 200, 190),
    'E': (150, 200, 190),
    'F': (150, 200, 190),
    'G': (150, 200, 190),
    'H': (150, 200, 190),
    'I': (150, 200, 190),
    'J': (150, 200, 190),
    'K': (150, 200, 190),
    'L': (150, 200, 190)
}

# --- DRAW FUNCTIONS ---
def draw_board(board):
    cell_size = 60
    margin = 6
    offset_x = 320
    offset_y = 80

    # Background
    pygame.draw.rect(screen, BG_COLOR, (0, 0, 1000, 700))
    pygame.draw.rect(screen, PANEL_COLOR, (0, 0, 300, 700), border_radius=15)

    # Title

    board_w = (cell_size + margin) * puzzle.boardwidth - margin
    board_h = (cell_size + margin) * puzzle.boardheight - margin

    # Exit
    exit_row = 2
    exit_y1 = offset_y + exit_row * (cell_size + margin)
    exit_y2 = exit_y1 + cell_size

    # Draw grid borders
    pygame.draw.line(screen, GRID_COLOR, (offset_x - 5, offset_y - 5),
                     (offset_x + board_w + 5, offset_y - 5), 4)
    pygame.draw.line(screen, GRID_COLOR, (offset_x - 5, offset_y + board_h + 5),
                     (offset_x + board_w + 5, offset_y + board_h + 5), 4)
    pygame.draw.line(screen, GRID_COLOR, (offset_x - 5, offset_y - 5),
                     (offset_x - 5, offset_y + board_h + 5), 4)
    pygame.draw.line(screen, GRID_COLOR,
                     (offset_x + board_w + 5, offset_y - 5),
                     (offset_x + board_w + 5, exit_y1 - 5), 4)
    pygame.draw.line(screen, GRID_COLOR,
                     (offset_x + board_w + 5, exit_y2 + 5),
                     (offset_x + board_w + 5, offset_y + board_h + 5), 4)

    # === Draw coordinate numbers ===
    num_font = pygame.font.SysFont("poppins", 18, bold=True)

    # X-axis numbers (top)
    for col in range(puzzle.boardwidth):
        x = offset_x + col * (cell_size + margin) + cell_size / 2
        y = offset_y - 25  # ABOVE the board
        label = num_font.render(str(col), True, (200, 200, 200))
        label_rect = label.get_rect(center=(x, y))
        screen.blit(label, label_rect)

    # Y-axis numbers (left)
    for row in range(puzzle.boardheight):
        x = offset_x - 25  # LEFT side
        y = offset_y + row * (cell_size + margin) + cell_size / 2
        label = num_font.render(str(row), True, (200, 200, 200))
        label_rect = label.get_rect(center=(x, y))
        screen.blit(label, label_rect)

    drawn = set()
    for i in range(puzzle.boardheight):
        for j in range(puzzle.boardwidth):
            cell = board[i][j]
            if cell not in drawn and cell != ' ':
                drawn.add(cell)
                coords = [(r, c) for r in range(puzzle.boardheight)
                                   for c in range(puzzle.boardwidth)
                                   if board[r][c] == cell]

                min_row = min(r for r, _ in coords)
                max_row = max(r for r, _ in coords)
                min_col = min(c for _, c in coords)
                max_col = max(c for _, c in coords)

                x = offset_x + min_col * (cell_size + margin)
                y = offset_y + min_row * (cell_size + margin)
                width = (max_col - min_col + 1) * (cell_size + margin) - margin
                height = (max_row - min_row + 1) * (cell_size + margin) - margin

                color = color_map.get(cell, (150, 200, 190))
                pygame.draw.rect(screen, color, (x, y, width, height), border_radius=10)
                pygame.draw.rect(screen, GRID_COLOR, (x, y, width, height), 2, border_radius=10)

                label = font.render(cell, True, (10, 10, 10))
                label_rect = label.get_rect(center=(x + width / 2, y + height / 2))
                screen.blit(label, label_rect)

def draw_text(label, value, y):
    label_surf = font.render(label, True, (200, 200, 200))
    value_surf = font.render(value, True, HIGHLIGHT)
    screen.blit(label_surf, (40, y))
    screen.blit(value_surf, (160, y))

def draw_stats(index, cost, elapsed_time, move, solution_time):
    info_y = 120
    spacing = 40
    draw_text("Algorithm:", algorithm, info_y)
    draw_text("Step:", f"{index}/{cost}", info_y + spacing)
    draw_text("Cost:", str(cost), info_y + spacing * 2)
    draw_text("Search Time:", f"{solution_time:.3f} s", info_y + spacing * 3)
    draw_text("Display Time:", f"{elapsed_time:.2f} s", info_y + spacing * 4)
    draw_text("Move:", move, info_y + spacing * 5)

# === ANIMATION LOOP ===
running = True
index = 0
delay = 700
last_update = pygame.time.get_ticks()
start_time = time.time()
elapsed_time = 0
goal_reached = False

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    current_time = pygame.time.get_ticks()

    if not goal_reached and current_time - last_update >= delay:
        if index < len(solution_path) - 1:
            index += 1
            last_update = current_time
        else:
            goal_reached = True
            elapsed_time = time.time() - start_time

    if not goal_reached:
        elapsed_time = time.time() - start_time

    move = solution_moves[index - 1] if index > 0 and index - 1 < len(solution_moves) else ""

    draw_board(solution_path[index])
    draw_stats(index, cost, elapsed_time, str(move), solution_time)

    if goal_reached:
        msg_font = pygame.font.Font(None, 28)
        text = msg_font.render(f"Goal reached in {elapsed_time:.2f}s!", True, (255, 100, 100))
        screen.blit(text, (60, 380))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
