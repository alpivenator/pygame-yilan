"""Klavye ile oynanan minimal Pygame yılan oyunu."""

from __future__ import annotations

import argparse
import math
import os
import random
import sys
import tomllib
import warnings
from dataclasses import dataclass, field
from typing import Sequence

import pygame

GRID = 20
BASE_CELL = 28
BASE_MARGIN_X = 120
BASE_HEADER_HEIGHT = 62
BASE_HEADER_PAD = 20
BASE_HEADER_BASELINE = 40
BASE_HEADER_SPEED_Y = 10
BASE_HEADER_HINT_Y = 36
BASE_STAT_GAP = 10
BASE_STAT_BLOCK_GAP = 28
BASE_OVERLAY_GAP = 26
BASE_OVERLAY_LINE_GAP = 10
BASE_BOARD_RADIUS = 10
BASE_FONT_SIZES = {
    "label": 18,
    "value": 28,
    "side": 20,
    "hint": 16,
    "title": 56,
    "body": 22,
}

BASE_WINDOW_SIZE = (
    GRID * BASE_CELL + BASE_MARGIN_X * 2,
    GRID * BASE_CELL + BASE_HEADER_HEIGHT,
)
DEFAULT_SCALE = 1.25
MIN_SCALE = 0.5
MAX_SCALE = 3.0

START_TICK_MS = 130
MIN_TICK_MS = 65
TICK_STEP_MS = 4
FOOD_POINTS = 10
SMOKE_TEST_TICKS = 400
FRAME_CAP = 0
FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "fonts")
FONT_REGULAR = os.path.join(FONT_DIR, "PixelifySans-Regular.ttf")
FONT_BOLD = os.path.join(FONT_DIR, "PixelifySans-SemiBold.ttf")
CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.toml")
HINT_TEXT = "P duraklat  ·  R yeniden başlat  ·  F11 tam ekran  ·  ESC çık"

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
OVERLAY_LINE = (178, 188, 224)
ACCENT = (154, 245, 96)
ACCENT_SOFT = (86, 220, 190)
SNAKE_TAIL = (26, 130, 200)
SNAKE_MID = (56, 220, 190)
SNAKE_HEAD = (154, 245, 96)
FOOD = (255, 92, 92)
FOOD_GLOW = (255, 150, 120)
EYE_WHITE = (245, 248, 255)
EYE_DARK = (14, 16, 26)


@dataclass(frozen=True)
class Layout:
    """Pencere ölçüsünden türeyen tahta, header ve font ölçüleri."""

    scale: float
    cell: int
    header_height: int
    header_pad: int
    header_baseline: int
    header_speed_y: int
    header_hint_y: int
    stat_gap: int
    stat_block_gap: int
    overlay_gap: int
    overlay_line_gap: int
    board_radius: int
    board_size: int
    board_x: int
    board_y: int
    window_size: tuple[int, int]
    glow_radius: int
    food_glow_radius: int
    font_sizes: dict[str, int]

    def board_rect(self) -> pygame.Rect:
        return pygame.Rect(self.board_x, self.board_y, self.board_size, self.board_size)

    def cell_center(self, cell: tuple[int, int]) -> tuple[int, int]:
        x, y = cell
        return (
            self.board_x + x * self.cell + self.cell // 2,
            self.board_y + y * self.cell + self.cell // 2,
        )


@dataclass(frozen=True)
class Settings:
    scale: float = DEFAULT_SCALE
    fullscreen: bool = False


def clamp_scale(scale: float) -> float:
    try:
        value = float(scale)
    except (TypeError, ValueError):
        return DEFAULT_SCALE
    if not math.isfinite(value):
        return DEFAULT_SCALE
    return max(MIN_SCALE, min(MAX_SCALE, value))


def scaled(base: int, scale: float, minimum: int = 1) -> int:
    return max(minimum, round(base * scale))


def make_layout(scale: float, cell: int, header_height: int, window_size: tuple[int, int]) -> Layout:
    """Ölçek ve pencere ölçüsünden tam yerleşimi üretir."""
    scale = clamp_scale(scale)
    board_size = GRID * cell
    width, height = max(1, window_size[0]), max(1, window_size[1])
    board_x = max(0, (width - board_size) // 2)
    slack = max(0, height - header_height - board_size)
    board_y = header_height + slack // 2
    return Layout(
        scale=scale,
        cell=cell,
        header_height=header_height,
        header_pad=scaled(BASE_HEADER_PAD, scale, 4),
        header_baseline=scaled(BASE_HEADER_BASELINE, scale, 12),
        header_speed_y=scaled(BASE_HEADER_SPEED_Y, scale, 2),
        header_hint_y=scaled(BASE_HEADER_HINT_Y, scale, 8),
        stat_gap=scaled(BASE_STAT_GAP, scale, 2),
        stat_block_gap=scaled(BASE_STAT_BLOCK_GAP, scale, 4),
        overlay_gap=scaled(BASE_OVERLAY_GAP, scale, 8),
        overlay_line_gap=scaled(BASE_OVERLAY_LINE_GAP, scale, 3),
        board_radius=scaled(BASE_BOARD_RADIUS, scale, 3),
        board_size=board_size,
        board_x=board_x,
        board_y=board_y,
        window_size=(width, height),
        glow_radius=cell + scaled(6, scale, 2),
        food_glow_radius=max(4, round(cell * 1.25)),
        font_sizes={name: max(8, round(size * scale)) for name, size in BASE_FONT_SIZES.items()},
    )


def layout_from_scale(scale: float) -> Layout:
    """Pencereli mod: tasarım ölçüsü ölçekle çarpılır, oran korunur."""
    scale = clamp_scale(scale)
    cell = max(6, round(BASE_CELL * scale))
    header = max(28, round(BASE_HEADER_HEIGHT * scale))
    margin = max(8, round(BASE_MARGIN_X * scale))
    board = GRID * cell
    return make_layout(scale, cell, header, (board + margin * 2, board + header))


def layout_from_window(width: int, height: int) -> Layout:
    """Serbest pencere: tahta sığacak şekilde küçültülür, artan alan kenara dağılır."""
    width = max(1, int(width))
    height = max(1, int(height))
    scale = clamp_scale(min(width / BASE_WINDOW_SIZE[0], height / BASE_WINDOW_SIZE[1]))
    cell = max(6, round(BASE_CELL * scale))
    header = max(28, round(BASE_HEADER_HEIGHT * scale))
    while cell > 4 and (GRID * cell > width or GRID * cell + header > height):
        cell -= 1
    if GRID * cell + header > height:
        header = max(1, height - GRID * cell)
    return make_layout(scale, cell, header, (width, height))


def load_settings(path: str = CONFIG_PATH) -> Settings:
    """config.toml okur; dosya yoksa veya bozuksa varsayılanları döndürür."""
    scale = DEFAULT_SCALE
    fullscreen = False
    if os.path.exists(path):
        try:
            with open(path, "rb") as handle:
                data = tomllib.load(handle)
        except (OSError, tomllib.TOMLDecodeError) as exc:
            print(f"config.toml okunamadı ({exc}); varsayılan ayarlar kullanılıyor.", file=sys.stderr)
        else:
            raw_scale = data.get("scale", scale)
            if isinstance(raw_scale, (int, float)) and not isinstance(raw_scale, bool):
                scale = clamp_scale(raw_scale)
            else:
                print("config.toml: 'scale' sayı olmalı; varsayılan kullanılıyor.", file=sys.stderr)
            raw_fullscreen = data.get("fullscreen", fullscreen)
            if isinstance(raw_fullscreen, bool):
                fullscreen = raw_fullscreen
            else:
                print("config.toml: 'fullscreen' true/false olmalı; varsayılan kullanılıyor.", file=sys.stderr)
    return Settings(scale=scale, fullscreen=fullscreen)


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
    layout: Layout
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


def lerp_snake(layout: Layout, prev: list[tuple[int, int]], cur: list[tuple[int, int]], t: float) -> list[tuple[float, float]]:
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
        points.append(layout.cell_center(lerp_cell(origin, cell, t)))
    return points


def snake_points(layout: Layout, state: GameState, alpha: float) -> list[tuple[float, float]]:
    if state.paused or state.game_over:
        alpha = 0.0
    return lerp_snake(layout, state.prev_snake or state.snake, state.snake, max(0.0, min(1.0, alpha)))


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


def build_background(layout: Layout) -> pygame.Surface:
    width, height = layout.window_size
    surface = pygame.Surface(layout.window_size)
    span = max(1, height - 1)
    for y in range(height):
        pygame.draw.line(surface, lerp_color(BG_TOP, BG_BOTTOM, y / span), (0, y), (width, y))

    rect = layout.board_rect()
    cell = layout.cell
    pygame.draw.rect(surface, BOARD_BG, rect, border_radius=layout.board_radius)

    for y in range(GRID):
        for x in range(GRID):
            tone = BOARD_CELL_A if (x + y) % 2 == 0 else BOARD_CELL_B
            pygame.draw.rect(
                surface,
                tone,
                pygame.Rect(rect.x + x * cell, rect.y + y * cell, cell, cell),
            )

    for i in range(1, GRID):
        x = rect.x + i * cell
        pygame.draw.line(surface, GRID_LINE, (x, rect.y), (x, rect.bottom))
        y = rect.y + i * cell
        pygame.draw.line(surface, GRID_LINE, (rect.x, y), (rect.right, y))

    pygame.draw.rect(
        surface,
        BOARD_BORDER,
        rect.inflate(2, 2),
        width=1,
        border_radius=layout.board_radius + 1,
    )
    pygame.draw.rect(
        surface,
        BOARD_BORDER,
        rect,
        width=max(1, round(2 * layout.scale)),
        border_radius=layout.board_radius,
    )

    surface.blit(build_vignette(layout), (0, 0))
    return surface


def build_vignette(layout: Layout) -> pygame.Surface:
    width, height = layout.window_size
    overlay = pygame.Surface(layout.window_size, pygame.SRCALPHA)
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


def load_font(size: int, bold: bool = False) -> pygame.font.Font:
    """Pixel fontu yükler; dosya yoksa pygame'in varsayılan fontuna düşer."""
    path = FONT_BOLD if bold else FONT_REGULAR
    if os.path.exists(path):
        return pygame.font.Font(path, size)
    return pygame.font.Font(None, size)


def load_fonts(layout: Layout) -> dict[str, pygame.font.Font]:
    sizes = layout.font_sizes
    return {
        "label": load_font(sizes["label"]),
        "value": load_font(sizes["value"], bold=True),
        "side": load_font(sizes["side"], bold=True),
        "hint": load_font(sizes["hint"]),
        "title": load_font(sizes["title"], bold=True),
        "body": load_font(sizes["body"]),
    }


def load_assets(layout: Layout) -> Assets:
    fonts = load_fonts(layout)
    return Assets(
        layout=layout,
        background=build_background(layout),
        glow=radial_glow(layout.glow_radius, SNAKE_HEAD, 105),
        food_glow=radial_glow(layout.food_glow_radius, FOOD_GLOW, 95),
        font_label=fonts["label"],
        font_value=fonts["value"],
        font_side=fonts["side"],
        font_hint=fonts["hint"],
        font_title=fonts["title"],
        font_body=fonts["body"],
    )


def draw_glow(screen: pygame.Surface, glow: pygame.Surface, center: tuple[float, float]) -> None:
    screen.blit(glow, glow.get_rect(center=(int(center[0]), int(center[1]))))


def draw_food(screen: pygame.Surface, assets: Assets, food: tuple[int, int], now: int) -> None:
    if food == (-1, -1):
        return
    layout = assets.layout
    center = layout.cell_center(food)
    pulse = 0.5 + 0.5 * math.sin(now / 170.0)
    draw_glow(screen, assets.food_glow, center)
    radius = max(3, int(layout.cell * (0.30 + 0.04 * pulse)))
    pygame.draw.circle(screen, FOOD, center, radius)
    highlight = (center[0] - radius * 0.30, center[1] - radius * 0.32)
    pygame.draw.circle(screen, lerp_color(FOOD, EYE_WHITE, 0.6), highlight, max(1, int(radius * 0.34)))


def draw_snake(screen: pygame.Surface, assets: Assets, state: GameState, alpha: float) -> None:
    layout = assets.layout
    points = snake_points(layout, state, alpha)
    if not points:
        return

    cell = layout.cell
    body_width = max(3, round(cell * 0.75))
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

    rim_width = max(1, round(body_width / 3))
    for index in range(total - 1, 0, -1):
        color = lerp_color(gradient_color(index / max(1, total - 1)), EYE_WHITE, 0.20)
        pygame.draw.line(screen, color, points[index - 1], points[index], width=rim_width)
    pygame.draw.line(screen, lerp_color(head_color, EYE_WHITE, 0.22), points[0], points[1], width=rim_width)

    draw_eyes(screen, layout, head, state.direction)


def draw_eyes(screen: pygame.Surface, layout: Layout, head: tuple[float, float], direction: tuple[int, int]) -> None:
    cell = layout.cell
    cx, cy = head
    dx, dy = direction
    side_x, side_y = -dy, dx
    forward = cell * 0.22
    offset = cell * 0.20
    eye_radius = max(2, int(cell * 0.115))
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
    layout = assets.layout
    label = assets.font_label.render(label_text, False, TEXT_DIM)
    value = assets.font_value.render(value_text, False, value_color)
    screen.blit(label, (x, layout.header_baseline - assets.font_label.get_ascent()))
    value_x = x + label.get_width() + layout.stat_gap
    screen.blit(value, (value_x, layout.header_baseline - assets.font_value.get_ascent()))
    return value_x + value.get_width()


def draw_header(screen: pygame.Surface, assets: Assets, state: GameState) -> None:
    layout = assets.layout
    width = layout.window_size[0]
    pygame.draw.line(
        screen,
        BOARD_BORDER,
        (0, layout.header_height - 1),
        (width, layout.header_height - 1),
    )

    x = blit_stat(screen, assets, layout.header_pad, "SKOR", str(state.score), ACCENT)
    blit_stat(screen, assets, x + layout.stat_block_gap, "REKOR", str(state.best), ACCENT_SOFT)

    right = width - layout.header_pad
    speed = assets.font_side.render(f"{1000 / state.tick_ms:.1f} adım/sn", False, ACCENT_SOFT)
    screen.blit(speed, (right - speed.get_width(), layout.header_speed_y))
    hint = assets.font_hint.render(HINT_TEXT, False, TEXT_DIM)
    screen.blit(hint, (right - hint.get_width(), layout.header_hint_y))


def draw_overlay(screen: pygame.Surface, assets: Assets, title: str, lines: Sequence[str]) -> None:
    layout = assets.layout
    board = layout.board_rect()
    veil = pygame.Surface(board.size, pygame.SRCALPHA)
    veil.fill((6, 7, 11, 255))
    screen.blit(veil, board.topleft)

    center_x = board.centerx
    center_y = board.centery
    title_surface = assets.font_title.render(title, False, TEXT)

    line_gap = layout.overlay_line_gap
    line_height = assets.font_body.get_height() + line_gap
    gap = layout.overlay_gap
    block_height = title_surface.get_height() + gap + line_height * len(lines) - line_gap
    top = center_y - block_height // 2

    screen.blit(title_surface, title_surface.get_rect(midtop=(center_x, top)))
    y = top + title_surface.get_height() + gap
    for line in lines:
        surface = assets.font_body.render(line, False, OVERLAY_LINE)
        screen.blit(surface, surface.get_rect(midtop=(center_x, y)))
        y += line_height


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
    if key == pygame.K_F11:
        return "fullscreen"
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


def set_display_mode(size: tuple[int, int], flags: int = 0) -> pygame.Surface:
    """Pencereyi açar; döşeyen pencere yöneticisinin zorunlu boyut değişimini sessizce kabul eder.

    Bazı pencere yöneticileri istenen boyutu yok sayıp pencereyi kendisi
    boyutlandırır. pygame bunu RuntimeWarning olarak basar; gerçek boyut
    `get_size()` üzerinden okunup yerleşim yeniden hesaplandığı için uyarı
    gürültüden ibarettir.
    """
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return pygame.display.set_mode(size, flags)


def run_game(assets: Assets) -> int:
    screen = pygame.display.get_surface()
    clock = pygame.time.Clock()
    state = new_state()
    accumulator = 0.0
    fullscreen = False
    windowed_size = assets.layout.window_size

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif not fullscreen and event.type in (pygame.VIDEORESIZE, pygame.WINDOWRESIZED):
                # SDL2, RESIZABLE pencerede display surface'i kendisi yeniden
                # boyutlandırır; burada set_mode çağırmak gerekmez. Eski `screen`
                # referansı geçersiz olabileceği için yüzeyi yeniden al.
                screen = pygame.display.get_surface()
                width, height = screen.get_size()
                size = (max(1, width), max(1, height))
                # Karşılaştırma pencerenin yeni boyutuyla değil, çizili arka
                # planın (layout) boyutuyla yapılır; aksi halde surface zaten
                # güncellendiği için yenileme hiç tetiklenmez.
                if size != assets.layout.window_size:
                    windowed_size = size
                    assets = load_assets(layout_from_window(*size))
            elif event.type == pygame.KEYDOWN:
                action = handle_key(state, event.key)
                if action == "quit":
                    running = False
                elif action == "fullscreen":
                    fullscreen = not fullscreen
                    if fullscreen:
                        screen = set_display_mode((0, 0), pygame.FULLSCREEN)
                    else:
                        screen = set_display_mode(windowed_size, pygame.RESIZABLE)
                    assets = load_assets(layout_from_window(*screen.get_size()))

        accumulator += clock.tick(FRAME_CAP) / 1000.0
        while accumulator * 1000.0 >= state.tick_ms:
            accumulator -= state.tick_ms / 1000.0
            advance(state)

        draw(screen, assets, state, pygame.time.get_ticks(), accumulator * 1000.0 / state.tick_ms)
        pygame.display.flip()

    return 0


def verify_interpolation(layout: Layout) -> bool:
    """Ara konum hesabını sayısal olarak doğrular (büyüme ve kayma dahil)."""
    prev = [(5, 5), (4, 5), (3, 5)]
    cur = [(6, 5), (5, 5), (4, 5), (3, 5)]

    start = layout.cell_center(prev[0])
    end = layout.cell_center(cur[0])
    neck_start = layout.cell_center(prev[1])
    neck_end = layout.cell_center(cur[1])
    mid = lerp_snake(layout, prev, cur, 0.5)
    if len(mid) != len(cur):
        return False
    if mid[0] != ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2):
        return False
    if mid[1] != ((neck_start[0] + neck_end[0]) / 2, (neck_start[1] + neck_end[1]) / 2):
        return False
    grown_tail = layout.cell_center(cur[-1])
    return abs(mid[-1][0] - grown_tail[0]) < 1e-9 and abs(mid[-1][1] - grown_tail[1]) < 1e-9


def verify_layouts() -> bool:
    """Farklı pencere ölçülerinde tahta ve header'ın taşmadığını doğrular."""
    ok = True
    for width, height in ((800, 622), (1000, 778), (1200, 933), (1920, 1080), (640, 480)):
        layout = layout_from_window(width, height)
        fonts = load_fonts(layout)
        board = layout.board_rect()
        problems: list[str] = []

        if layout.window_size != (width, height):
            problems.append("pencere ölçüsü")
        if board.left < 0 or board.top < 0 or board.right > width or board.bottom > height:
            problems.append("tahta taşması")
        if board.width != GRID * layout.cell:
            problems.append("tahta/hücre uyumu")
        if layout.header_baseline - fonts["value"].get_ascent() < 0:
            problems.append("başlık üst kesilmesi")
        if layout.header_hint_y + fonts["hint"].get_height() > layout.header_height:
            problems.append("ipucu alt kesilmesi")

        stats_end = (
            layout.header_pad
            + fonts["label"].size("SKOR")[0]
            + layout.stat_gap
            + fonts["value"].size("99999")[0]
            + layout.stat_block_gap
            + fonts["label"].size("REKOR")[0]
            + layout.stat_gap
            + fonts["value"].size("99999")[0]
        )
        speed_x = width - layout.header_pad - fonts["side"].size("7.7 adım/sn")[0]
        hint_x = width - layout.header_pad - fonts["hint"].size(HINT_TEXT)[0]
        if stats_end >= min(speed_x, hint_x):
            problems.append("başlık çakışması")

        if problems:
            ok = False
            print(f"yerleşim {width}x{height}: {', '.join(problems)}")
    return ok


def run_smoke_test(assets: Assets, ticks: int) -> int:
    """Pencereyi açmadan oyun mantığını, yerleşimi ve çizimi doğrular."""
    interpolated = verify_interpolation(assets.layout)
    layouts_ok = verify_layouts()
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
    print(f"yerleşim doğrulaması: {'geçti' if layouts_ok else 'KALDI'}")
    return 0 if interpolated and layouts_ok else 1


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
    parser.add_argument("--scale", type=float, default=None, help="Pencere ölçeği (config.toml değerini geçersiz kılar)")
    parser.add_argument("--fullscreen", action="store_true", default=None, help="Tam ekran başlat")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    if args.smoke_test:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

    settings = load_settings()
    if args.scale is not None:
        settings = Settings(scale=clamp_scale(args.scale), fullscreen=settings.fullscreen)
    if args.fullscreen is not None:
        settings = Settings(scale=settings.scale, fullscreen=args.fullscreen)

    pygame.init()
    pygame.display.set_caption("Yılan")
    if settings.fullscreen:
        screen = set_display_mode((0, 0), pygame.FULLSCREEN)
        layout = layout_from_window(*screen.get_size())
    else:
        layout = layout_from_scale(settings.scale)
        screen = set_display_mode(layout.window_size, pygame.RESIZABLE)
        if screen.get_size() != layout.window_size:
            layout = layout_from_window(*screen.get_size())
    assets = load_assets(layout)

    code = run_smoke_test(assets, args.ticks) if args.smoke_test else run_game(assets)
    pygame.quit()
    return code


if __name__ == "__main__":
    sys.exit(main())
