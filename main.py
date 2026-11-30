"""Klavye ile oynanan minimal Pygame yılan oyunu."""

from __future__ import annotations

import argparse
import math
import os
import random
import sys
from dataclasses import dataclass, field
from typing import Sequence

import pygame

GRID = 20
CELL = 28
BOARD_SIZE = GRID * CELL
MARGIN_X = 120
HEADER_HEIGHT = 62
WINDOW_SIZE = (BOARD_SIZE + MARGIN_X * 2, BOARD_SIZE + HEADER_HEIGHT)

START_TICK_MS = 130
MIN_TICK_MS = 65
TICK_STEP_MS = 4
FOOD_POINTS = 10
SMOKE_TEST_TICKS = 400
FRAME_CAP = 0
HEAD_GLOW_RADIUS = CELL + 6
FOOD_GLOW_RADIUS = int(CELL * 1.25)
HEADER_PAD = 20

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
DIRECTIONS = (UP, DOWN, LEFT, RIGHT)

KEY_DIRECTIONS = {
    pygame.K_UP: UP,
    pygame.K_w: UP,
    pygame.K_DOWN: DOWN,
    pygame.K_s: DOWN,
    pygame.K_LEFT: LEFT,
    pygame.K_a: LEFT,
    pygame.K_RIGHT: RIGHT,
    pygame.K_d: RIGHT,
}

BG_TOP = (20, 22, 46)
BG_BOTTOM = (7, 7, 18)
VIGNETTE = (0, 0, 0)
BOARD_BG = (17, 19, 36)
BOARD_CELL_A = (23, 27, 49)
BOARD_CELL_B = (19, 22, 41)
BOARD_BORDER = (88, 96, 158)
GRID_LINE = (29, 33, 57)
TEXT = (233, 238, 255)
TEXT_DIM = (124, 133, 178)
ACCENT = (154, 245, 96)
ACCENT_SOFT = (86, 220, 190)
SNAKE_TAIL = (26, 130, 200)
SNAKE_MID = (56, 220, 190)
SNAKE_HEAD = (154, 245, 96)
FOOD = (255, 92, 92)
FOOD_GLOW = (255, 150, 120)
EYE_WHITE = (245, 248, 255)
EYE_DARK = (14, 16, 26)


@dataclass
class GameState:
    snake: list[tuple[int, int]]
    direction: tuple[int, int]
    next_direction: tuple[int, int]
    food: tuple[int, int]
    score: int = 0
    best: int = 0
    tick_ms: int = START_TICK_MS
    game_over: bool = False
    won: bool = False
    paused: bool = False
    rng: random.Random = field(default_factory=random.Random)
    prev_snake: list[tuple[int, int]] = field(default_factory=list)

    def reset(self) -> None:
        fresh = new_state(self.rng, best=self.best)
        self.__dict__.update(fresh.__dict__)


@dataclass
class Assets:
    background: pygame.Surface
    glow: pygame.Surface
    food_glow: pygame.Surface
    font_label: pygame.font.Font
    font_value: pygame.font.Font
    font_side: pygame.font.Font
    font_hint: pygame.font.Font
    font_title: pygame.font.Font
    font_body: pygame.font.Font


def new_state(rng: random.Random | None = None, best: int = 0) -> GameState:
    rng = rng or random.Random()
    center_y = GRID // 2
    start_x = GRID // 4
    snake = [(start_x - i, center_y) for i in range(3)]
    state = GameState(
        snake=snake,
        prev_snake=list(snake),
        direction=RIGHT,
        next_direction=RIGHT,
        food=(0, 0),
        best=best,
        rng=rng,
    )
    state.food = spawn_food(state)
    return state


def spawn_food(state: GameState) -> tuple[int, int]:
    free = [cell for cell in board_cells() if cell not in set(state.snake)]
    if not free:
        return (-1, -1)
    return state.rng.choice(free)


def board_cells() -> list[tuple[int, int]]:
    return [(x, y) for y in range(GRID) for x in range(GRID)]


def is_opposite(a: tuple[int, int], b: tuple[int, int]) -> bool:
    return a[0] == -b[0] and a[1] == -b[1]


def advance(state: GameState) -> None:
    """Bir tick ilerletir: yönü uygular, çarpışmayı denetler, meyveyi yer."""
    if state.game_over or state.paused:
        return

    state.direction = state.next_direction
    state.prev_snake = list(state.snake)
    head_x, head_y = state.snake[0]
    dx, dy = state.direction
    new_head = (head_x + dx, head_y + dy)

    x, y = new_head
    if not (0 <= x < GRID and 0 <= y < GRID):
        state.game_over = True
        state.best = max(state.best, state.score)
        return

    growing = new_head == state.food
    body = state.snake if growing else state.snake[:-1]
    if new_head in body:
        state.game_over = True
        state.best = max(state.best, state.score)
        return

    state.snake.insert(0, new_head)
    if not growing:
        state.snake.pop()
        return

    state.score += FOOD_POINTS
    state.tick_ms = max(MIN_TICK_MS, state.tick_ms - TICK_STEP_MS)
    state.food = spawn_food(state)
    if state.food == (-1, -1):
        state.won = True
        state.game_over = True
        state.best = max(state.best, state.score)


def board_rect() -> pygame.Rect:
    return pygame.Rect(MARGIN_X, HEADER_HEIGHT, BOARD_SIZE, BOARD_SIZE)


def cell_center(cell: tuple[int, int]) -> tuple[int, int]:
    x, y = cell
    return (MARGIN_X + x * CELL + CELL // 2, HEADER_HEIGHT + y * CELL + CELL // 2)


def lerp_color(start: tuple[int, int, int], end: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return tuple(round(a + (b - a) * t) for a, b in zip(start, end))


def gradient_color(depth: float) -> tuple[int, int, int]:
    """0 = baş, 1 = kuyruk; iki duraklı lime -> turkuaz -> mavi geçiş."""
    depth = max(0.0, min(1.0, depth))
    if depth < 0.5:
        return lerp_color(SNAKE_HEAD, SNAKE_MID, depth * 2)
    return lerp_color(SNAKE_MID, SNAKE_TAIL, (depth - 0.5) * 2)


def lerp_cell(start: tuple[int, int], end: tuple[int, int], t: float) -> tuple[float, float]:
    return (
        start[0] + (end[0] - start[0]) * t,
        start[1] + (end[1] - start[1]) * t,
    )


def lerp_snake(prev: list[tuple[int, int]], cur: list[tuple[int, int]], t: float) -> list[tuple[float, float]]:
    """İki tick arasındaki ara konumları hesaplar.

    `cur[i] == prev[i - 1]` olduğu için her segment bir hücre geri kayar;
    büyümede kalan son segment `prev[-1]` üzerinde durur.
    """
    points: list[tuple[float, float]] = []
    for index, cell in enumerate(cur):
        if index == 0:
            origin = prev[0] if prev else cell
        elif index < len(prev):
            origin = prev[index]
        else:
            origin = prev[-1]
        points.append(cell_center(lerp_cell(origin, cell, t)))
    return points


def snake_points(state: GameState, alpha: float) -> list[tuple[float, float]]:
    if state.paused or state.game_over:
        alpha = 0.0
    return lerp_snake(state.prev_snake or state.snake, state.snake, max(0.0, min(1.0, alpha)))


def radial_glow(radius: int, color: tuple[int, int, int], peak: int) -> pygame.Surface:
    size = radius * 2
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    steps = 20
    for step in range(steps, 0, -1):
        ratio = step / steps
        alpha = int(round(peak * (1.0 - ratio) ** 1.6))
        current = max(1, int(round(radius * ratio)))
        pygame.draw.circle(surface, (*color, alpha), (radius, radius), current)
    return surface


def build_background() -> pygame.Surface:
    surface = pygame.Surface(WINDOW_SIZE)
    height = WINDOW_SIZE[1] - 1
    for y in range(WINDOW_SIZE[1]):
        pygame.draw.line(surface, lerp_color(BG_TOP, BG_BOTTOM, y / height), (0, y), (WINDOW_SIZE[0], y))

    rect = board_rect()
    pygame.draw.rect(surface, BOARD_BG, rect, border_radius=10)

    for y in range(GRID):
        for x in range(GRID):
            tone = BOARD_CELL_A if (x + y) % 2 == 0 else BOARD_CELL_B
            pygame.draw.rect(
                surface,
                tone,
                pygame.Rect(rect.x + x * CELL, rect.y + y * CELL, CELL, CELL),
            )

    for i in range(1, GRID):
        x = rect.x + i * CELL
        pygame.draw.line(surface, GRID_LINE, (x, rect.y), (x, rect.bottom))
        y = rect.y + i * CELL
        pygame.draw.line(surface, GRID_LINE, (rect.x, y), (rect.right, y))

    pygame.draw.rect(surface, BOARD_BORDER, rect.inflate(2, 2), width=1, border_radius=11)
    pygame.draw.rect(surface, BOARD_BORDER, rect, width=2, border_radius=10)

    surface.blit(build_vignette(), (0, 0))
    return surface


def build_vignette() -> pygame.Surface:
    width, height = WINDOW_SIZE
    overlay = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
    steps = 16
    for step in range(1, steps + 1):
        inset_x = int(width * 0.5 * step / steps)
        inset_y = int(height * 0.5 * step / steps)
        alpha = 2 + 10 * (step / steps) ** 2
        frame = pygame.Rect(inset_x, inset_y, width - inset_x * 2, height - inset_y * 2)
        if frame.width <= 4 or frame.height <= 4:
            break
        pygame.draw.rect(overlay, (*VIGNETTE, int(alpha)), frame, width=2)
    return overlay


def load_assets() -> Assets:
    return Assets(
        background=build_background(),
        glow=radial_glow(HEAD_GLOW_RADIUS, SNAKE_HEAD, 105),
        food_glow=radial_glow(FOOD_GLOW_RADIUS, FOOD_GLOW, 95),
        font_label=pygame.font.Font(None, 24),
        font_value=pygame.font.Font(None, 30),
        font_side=pygame.font.Font(None, 28),
        font_hint=pygame.font.Font(None, 22),
        font_title=pygame.font.Font(None, 64),
        font_body=pygame.font.Font(None, 30),
    )


def draw_glow(screen: pygame.Surface, glow: pygame.Surface, center: tuple[float, float]) -> None:
    screen.blit(glow, glow.get_rect(center=(int(center[0]), int(center[1]))))


def draw_food(screen: pygame.Surface, assets: Assets, food: tuple[int, int], now: int) -> None:
    if food == (-1, -1):
        return
    center = cell_center(food)
    pulse = 0.5 + 0.5 * math.sin(now / 170.0)
    draw_glow(screen, assets.food_glow, center)
    radius = max(4, int(CELL * (0.30 + 0.04 * pulse)))
    pygame.draw.circle(screen, FOOD, center, radius)
    highlight = (center[0] - radius * 0.30, center[1] - radius * 0.32)
    pygame.draw.circle(screen, lerp_color(FOOD, EYE_WHITE, 0.6), highlight, max(1, int(radius * 0.34)))


def draw_snake(screen: pygame.Surface, assets: Assets, state: GameState, alpha: float) -> None:
    points = snake_points(state, alpha)
    if not points:
        return

    body_width = CELL - 7
    half = body_width / 2
    total = len(points)

    for index in range(total - 1, 0, -1):
        depth = index / max(1, total - 1)
        color = gradient_color(depth)
        pygame.draw.line(screen, color, points[index - 1], points[index], width=body_width)
        pygame.draw.circle(screen, color, points[index], int(half))

    head_depth = 0.0
    head_color = gradient_color(head_depth)
    pygame.draw.line(screen, head_color, points[0], points[1], width=body_width)
    pygame.draw.circle(screen, head_color, points[0], int(half + 1))

    head = points[0]
    draw_glow(screen, assets.glow, head)

    rim_width = max(1, body_width - 14)
    for index in range(total - 1, 0, -1):
        color = lerp_color(gradient_color(index / max(1, total - 1)), EYE_WHITE, 0.20)
        pygame.draw.line(screen, color, points[index - 1], points[index], width=rim_width)
    pygame.draw.line(screen, lerp_color(head_color, EYE_WHITE, 0.22), points[0], points[1], width=rim_width)

    draw_eyes(screen, head, state.direction)


def draw_eyes(screen: pygame.Surface, head: tuple[float, float], direction: tuple[int, int]) -> None:
    cx, cy = head
    dx, dy = direction
    side_x, side_y = -dy, dx
    forward = CELL * 0.22
    offset = CELL * 0.20
    eye_radius = max(2, int(CELL * 0.115))
    for sign in (-1, 1):
        ex = cx + dx * forward + side_x * offset * sign
        ey = cy + dy * forward + side_y * offset * sign
        pygame.draw.circle(screen, EYE_DARK, (ex, ey), eye_radius)
        pygame.draw.circle(
            screen,
            lerp_color(gradient_color(0.0), EYE_WHITE, 0.7),
            (ex + dx * eye_radius * 0.45, ey + dy * eye_radius * 0.45),
            max(1, eye_radius // 3),
        )


def blit_stat(
    screen: pygame.Surface,
    assets: Assets,
    x: int,
    label_text: str,
    value_text: str,
    value_color: tuple[int, int, int],
) -> int:
    label = assets.font_label.render(label_text, True, TEXT_DIM)
    screen.blit(label, (x, 22))
    value = assets.font_value.render(value_text, True, value_color)
    screen.blit(value, (x + label.get_width() + 10, 14))
    return x + label.get_width() + value.get_width() + 10


def draw_header(screen: pygame.Surface, assets: Assets, state: GameState) -> None:
    pygame.draw.line(screen, BOARD_BORDER, (0, HEADER_HEIGHT - 1), (WINDOW_SIZE[0], HEADER_HEIGHT - 1))

    x = blit_stat(screen, assets, HEADER_PAD, "SKOR", str(state.score), ACCENT)
    blit_stat(screen, assets, x + 28, "EN YÜKSEK", str(state.best), ACCENT_SOFT)

    right = WINDOW_SIZE[0] - HEADER_PAD
    speed = assets.font_side.render(f"{1000 / state.tick_ms:.1f} tick/sn", True, ACCENT_SOFT)
    screen.blit(speed, (right - speed.get_width(), 8))
    hint = assets.font_hint.render("P duraklat  ·  R yeniden başlat  ·  ESC çık", True, TEXT_DIM)
    screen.blit(hint, (right - hint.get_width(), 34))


def draw_overlay(screen: pygame.Surface, assets: Assets, title: str, lines: Sequence[str]) -> None:
    veil = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
    veil.fill((6, 7, 11, 176))
    screen.blit(veil, (0, 0))

    center_x = WINDOW_SIZE[0] // 2
    center_y = WINDOW_SIZE[1] // 2
    title_surface = assets.font_title.render(title, True, TEXT)
    screen.blit(title_surface, title_surface.get_rect(center=(center_x, center_y - 70)))

    offset = center_y + 10
    for line in lines:
        surface = assets.font_body.render(line, True, TEXT_DIM)
        screen.blit(surface, surface.get_rect(center=(center_x, offset)))
        offset += 34


def draw(screen: pygame.Surface, assets: Assets, state: GameState, now: int, alpha: float) -> None:
    screen.blit(assets.background, (0, 0))
    draw_food(screen, assets, state.food, now)
    draw_snake(screen, assets, state, alpha)
    draw_header(screen, assets, state)

    if state.won:
        draw_overlay(screen, assets, "Kazandın!", (f"Tahta {GRID}x{GRID} doldu.", f"Skor: {state.score}", "R ile yeniden başla"))
    elif state.game_over:
        draw_overlay(screen, assets, "Oyun bitti", (f"Skor: {state.score}", "R ile yeniden başla", "ESC ile çık"))
    elif state.paused:
        draw_overlay(screen, assets, "Duraklatıldı", ("P ile devam et", "ESC ile çık"))


def queue_turn(state: GameState, direction: tuple[int, int]) -> None:
    if state.game_over or direction == state.direction or is_opposite(direction, state.direction):
        return
    state.next_direction = direction


def handle_key(state: GameState, key: int) -> str | None:
    if key == pygame.K_ESCAPE:
        return "quit"
    if key in (pygame.K_p, pygame.K_SPACE):
        if not state.game_over:
            state.paused = not state.paused
        return None
    if key == pygame.K_r:
        state.reset()
        return None
    if key in KEY_DIRECTIONS:
        queue_turn(state, KEY_DIRECTIONS[key])
    return None


def run_game(assets: Assets) -> int:
    screen = pygame.display.get_surface()
    clock = pygame.time.Clock()
    state = new_state()
    accumulator = 0.0

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and handle_key(state, event.key) == "quit":
                running = False

        accumulator += clock.tick(FRAME_CAP) / 1000.0
        while accumulator * 1000.0 >= state.tick_ms:
            accumulator -= state.tick_ms / 1000.0
            advance(state)

        draw(screen, assets, state, pygame.time.get_ticks(), accumulator * 1000.0 / state.tick_ms)
        pygame.display.flip()

    return 0


def verify_interpolation() -> bool:
    """Ara konum hesabını sayısal olarak doğrular (büyüme ve kayma dahil)."""
    prev = [(5, 5), (4, 5), (3, 5)]
    cur = [(6, 5), (5, 5), (4, 5), (3, 5)]

    start = cell_center(prev[0])
    end = cell_center(cur[0])
    neck_start = cell_center(prev[1])
    neck_end = cell_center(cur[1])
    mid = lerp_snake(prev, cur, 0.5)
    if len(mid) != len(cur):
        return False
    if mid[0] != ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2):
        return False
    if mid[1] != ((neck_start[0] + neck_end[0]) / 2, (neck_start[1] + neck_end[1]) / 2):
        return False
    grown_tail = cell_center(cur[-1])
    return abs(mid[-1][0] - grown_tail[0]) < 1e-9 and abs(mid[-1][1] - grown_tail[1]) < 1e-9


def run_smoke_test(assets: Assets, ticks: int) -> int:
    """Pencereyi açmadan oyun mantığını ve çizimi doğrular."""
    interpolated = verify_interpolation()
    screen = pygame.display.get_surface()
    state = new_state(random.Random(7))
    games = 0

    for tick in range(ticks):
        if tick % 7 == 0:
            steer_to_center(state)
        advance(state)
        if state.game_over:
            games += 1
            state = new_state(random.Random(tick + 1), best=state.best)
        draw(screen, assets, state, pygame.time.get_ticks(), (tick % 11) / 10.0)
        pygame.display.flip()

    long_body = [(GRID - 2 - i, GRID // 2) for i in range(GRID - 2)]
    state.snake = long_body
    state.prev_snake = [(x - 1, y) for x, y in long_body]
    for phase, alpha in enumerate((0.0, 0.5, 1.0, 0.5)):
        draw(screen, assets, state, 500 + phase * 90, alpha)
        pygame.display.flip()

    state.game_over = True
    for phase, alpha in enumerate((0.0, 0.6, 1.0)):
        draw(screen, assets, state, 800 + phase * 90, alpha)
        pygame.display.flip()

    state.game_over = False
    state.paused = True
    for phase, alpha in enumerate((0.0, 0.8)):
        draw(screen, assets, state, 1100 + phase * 90, alpha)
        pygame.display.flip()
    state.paused = False

    print(f"smoke-test tamam: {ticks} tick, {games} oyun sonu, {len(state.snake)} segment, skor {state.score}")
    print(f"enterpolasyon doğrulaması: {'geçti' if interpolated else 'KALDI'}")
    return 0 if interpolated else 1


def steer_to_center(state: GameState) -> None:
    head_x, head_y = state.snake[0]
    candidates = [d for d in DIRECTIONS if d != state.direction and not is_opposite(d, state.direction)]
    if not candidates:
        return
    best = min(
        candidates,
        key=lambda d: (abs(head_x + d[0] - GRID / 2), abs(head_y + d[1] - GRID / 2)),
    )
    state.next_direction = best


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Minimal Pygame yılan oyunu")
    parser.add_argument("--smoke-test", action="store_true", help="Pencere açmadan kısa doğrulama koşusu")
    parser.add_argument("--ticks", type=int, default=SMOKE_TEST_TICKS, help="Smoke test tick sayısı")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    if args.smoke_test:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

    pygame.init()
    pygame.display.set_caption("Yılan")
    pygame.display.set_mode(WINDOW_SIZE)
    assets = load_assets()

    code = run_smoke_test(assets, args.ticks) if args.smoke_test else run_game(assets)
    pygame.quit()
    return code


if __name__ == "__main__":
    sys.exit(main())
