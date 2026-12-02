import os
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "docs" / "preview"

sys.path.insert(0, str(ROOT))

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

import main

OUT_DIR.mkdir(parents=True, exist_ok=True)

pygame.init()
settings = main.load_settings()
layout = main.layout_from_scale(settings.scale)
screen = pygame.display.set_mode(layout.window_size)
assets = main.load_assets(layout)
state = main.new_state(random.Random(3))

for _ in range(6):
    main.advance(state)

state.snake = [(10, 10), (9, 10), (8, 10), (8, 11), (7, 11), (6, 11), (5, 11), (5, 12), (4, 12), (3, 12)]
state.prev_snake = [(11, 10), (10, 10), (9, 10), (9, 11), (8, 11), (7, 11), (6, 11), (6, 12), (5, 12), (4, 12)]
state.direction = main.LEFT
state.score = 120
state.best = 340

main.draw(screen, assets, state, 400, 0.45)
pygame.image.save(screen, OUT_DIR / "preview_play.png")

state.paused = True
main.draw(screen, assets, state, 900, 0.9)
pygame.image.save(screen, OUT_DIR / "preview_paused.png")

state.paused = False
state.game_over = True
main.draw(screen, assets, state, 1200, 0.7)
pygame.image.save(screen, OUT_DIR / "preview_over.png")

pygame.quit()
print(f"ok: {OUT_DIR}")
