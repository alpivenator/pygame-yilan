import os
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

import main

pygame.init()
screen = pygame.display.set_mode(main.WINDOW_SIZE)
assets = main.load_assets()
state = main.new_state(random.Random(3))

for _ in range(6):
    main.advance(state)

state.snake = [(10, 10), (9, 10), (8, 10), (8, 11), (7, 11), (6, 11), (5, 11), (5, 12), (4, 12), (3, 12)]
state.prev_snake = [(11, 10), (10, 10), (9, 10), (9, 11), (8, 11), (7, 11), (6, 11), (6, 12), (5, 12), (4, 12)]
state.direction = main.LEFT
state.score = 120
state.best = 340

main.draw(screen, assets, state, 400, 0.45)
pygame.image.save(screen, "preview_play.png")

state.paused = True
main.draw(screen, assets, state, 900, 0.9)
pygame.image.save(screen, "preview_paused.png")

state.paused = False
state.game_over = True
main.draw(screen, assets, state, 1200, 0.7)
pygame.image.save(screen, "preview_over.png")

pygame.quit()
print("ok")
