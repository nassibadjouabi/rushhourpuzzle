def choose_algorithm():
    running = True
    selected_algorithm = None
    selected_heuristic = 1

    font = pygame.font.SysFont("poppins", 32)

    while running:
        screen.fill((240, 240, 240))

        title = font.render("Choose algorithm:", True, (0, 0, 0))
        bfs_btn = font.render("1️⃣ BFS", True, (0, 0, 200))
        astar_btn = font.render("2️⃣ A* (AStar)", True, (0, 0, 200))
        screen.blit(title, (100, 100))
        screen.blit(bfs_btn, (100, 160))
        screen.blit(astar_btn, (100, 200))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    selected_algorithm = 'BFS'
                    running = False
                elif event.key == pygame.K_2:
                    selected_algorithm = 'AStar'
                    running = False

    # Si AStar, demander l’heuristique
    if selected_algorithm == 'AStar':
        selected_heuristic = choose_heuristic()

    return selected_algorithm, selected_heuristic


def choose_heuristic():
    running = True
    selected = 1
    font = pygame.font.SysFont("poppins", 32)

    while running:
        screen.fill((240, 240, 240))
        title = font.render("Choose Heuristic (A*):", True, (0, 0, 0))
        h1 = font.render("1️⃣ Heuristic 1", True, (0, 0, 200))
        h2 = font.render("2️⃣ Heuristic 2", True, (0, 0, 200))
        h3 = font.render("3️⃣ Heuristic 3", True, (0, 0, 200))
        screen.blit(title, (100, 100))
        screen.blit(h1, (100, 160))
        screen.blit(h2, (100, 200))
        screen.blit(h3, (100, 240))
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    selected = 1
                    running = False
                elif event.key == pygame.K_2:
                    selected = 2
                    running = False
                elif event.key == pygame.K_3:
                    selected = 3
                    running = False
    return selected
