"""Изгиб Питона — игра на клеточном поле с замкнутыми границами."""

from random import choice

import pygame

SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
CENTER = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
ALL_CELLS = frozenset(
    (x * GRID_SIZE, y * GRID_SIZE)
    for x in range(GRID_WIDTH)
    for y in range(GRID_HEIGHT)
)

UP, DOWN = (0, -1), (0, 1)
LEFT, RIGHT = (-1, 0), (1, 0)
TURNS = {
    (pygame.K_UP, LEFT): UP,
    (pygame.K_UP, RIGHT): UP,
    (pygame.K_DOWN, LEFT): DOWN,
    (pygame.K_DOWN, RIGHT): DOWN,
    (pygame.K_LEFT, UP): LEFT,
    (pygame.K_LEFT, DOWN): LEFT,
    (pygame.K_RIGHT, UP): RIGHT,
    (pygame.K_RIGHT, DOWN): RIGHT,
}

BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (12, 45, 37)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)
SPEED = 12

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()


class GameObject:
    """Общий предок объектов на игровом поле."""

    def __init__(self, body_color=None):
        """Поместить объект в центр и задать его цвет."""
        self.position = CENTER
        self.body_color = body_color

    def draw(self):
        """Определить способ отрисовки в дочернем классе."""
        pass

    def cell_rect(self):
        """Вернуть границы текущей ячейки в пикселях."""
        return pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))


class Apple(GameObject):
    """Яблоко всегда занимает одну свободную клетку."""

    def __init__(self, occupied=(CENTER,)):
        """Разместить первое яблоко вне змейки."""
        super().__init__(APPLE_COLOR)
        self.randomize_position(occupied)

    def randomize_position(self, occupied=()):
        """Выбрать свободную ячейку с равной вероятностью."""
        free_cells = ALL_CELLS.difference(occupied)
        self.position = choice(tuple(free_cells)) if free_cells else None

    def draw(self):
        """Нарисовать красный квадрат с небольшим бликом."""
        if self.position is not None:
            rect = self.cell_rect()
            pygame.draw.rect(screen, self.body_color, rect, border_radius=4)
            shine = pygame.Rect(rect.x + 4, rect.y + 3, 5, 3)
            pygame.draw.rect(screen, (255, 205, 180), shine, border_radius=1)


class Snake(GameObject):
    """Змейка хранит координаты сегментов от головы до хвоста."""

    def __init__(self):
        """Начать игру с одного сегмента."""
        super().__init__(SNAKE_COLOR)
        self.reset()

    def reset(self):
        """Вернуться в центр и сбросить отложенный поворот."""
        self.position = CENTER
        self.positions = [CENTER]
        self.length = 1
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def get_head_position(self):
        """Вернуть координаты головы."""
        return self.positions[0]

    def update_direction(self):
        """Применить поворот на очередном шаге."""
        if self.next_direction is not None:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self, food=None):
        """Сделать шаг, сохранив хвост, если голова попала на яблоко."""
        x, y = self.get_head_position()
        dx, dy = self.direction
        self.position = (
            (x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, self.position)
        if self.position == food:
            self.length += 1
        self.last = None
        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def draw(self):
        """Стереть хвост, перекрасить прежнюю голову и нарисовать новую."""
        if self.last is not None:
            screen.fill(BOARD_BACKGROUND_COLOR, (self.last, (GRID_SIZE,) * 2))
        if self.length > 1:
            neck = pygame.Rect(self.positions[1], (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, self.body_color, neck)
            pygame.draw.rect(screen, BORDER_COLOR, neck, 1)
        head = self.cell_rect()
        pygame.draw.rect(screen, self.body_color, head, border_radius=4)
        dx, dy = self.direction
        for side in (-4, 4):
            eye_x = head.centerx + 4 * dx + side * dy
            eye_y = head.centery + 4 * dy + side * dx
            pygame.draw.circle(screen, BORDER_COLOR, (eye_x, eye_y), 2)


def handle_keys(game_object):
    """Обработать выход и разрешить один поворот за шаг."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return False
            if game_object.next_direction is None:
                key = (event.key, game_object.direction)
                game_object.next_direction = TURNS.get(key)
    return True


def main():
    """Запустить игру и вести рекорд длины до закрытия окна."""
    pygame.init()
    snake = Snake()
    apple = Apple(snake.positions)
    record = snake.length
    screen.fill(BOARD_BACKGROUND_COLOR)
    while True:
        clock.tick(SPEED)
        if not handle_keys(snake):
            break
        snake.update_direction()
        snake.move(apple.position)
        head = snake.get_head_position()
        if head == apple.position:
            record = max(record, snake.length)
            apple.randomize_position(snake.positions)

        if head in snake.positions[1:] or apple.position is None:
            snake.reset()
            apple.randomize_position(snake.positions)
            screen.fill(BOARD_BACKGROUND_COLOR)

        snake.draw()
        apple.draw()
        pygame.display.set_caption(
            f'Изгиб Питона   |   Длина: {snake.length}   |   Рекорд: {record}'
        )
        pygame.display.update()
    pygame.quit()


if __name__ == '__main__':
    main()
