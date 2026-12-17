"""Проверки правил игры и обработки ввода."""

import pytest


@pytest.mark.parametrize('direction, start, end', [
    ('RIGHT', (620, 0), (0, 0)),
    ('LEFT', (0, 0), (620, 0)),
    ('UP', (0, 0), (0, 460)),
    ('DOWN', (0, 460), (0, 0)),
])
def test_wrap(_the_snake, snake, direction, start, end):
    """Проверить переход через каждую из четырёх границ."""
    snake.positions = [start]
    snake.direction = getattr(_the_snake, direction)
    snake.move()
    assert snake.positions == [end]
    assert snake.last == start


def test_growth(_the_snake, snake):
    """При поедании яблока хвост остаётся на месте ровно один ход."""
    start = snake.get_head_position()
    food = (start[0] + _the_snake.GRID_SIZE, start[1])
    snake.move(food)
    assert snake.positions == [food, start]
    assert snake.length == 2
    assert snake.last is None
    snake.move()
    assert snake.last == start
    assert len(snake.positions) == 2


def test_last_cell(_the_snake, apple):
    """Яблоко может занимать только свободную клетку."""
    cells = _the_snake.ALL_CELLS
    apple.randomize_position(cells - {(0, 0)})
    assert apple.position == (0, 0)
    apple.randomize_position(cells)
    assert apple.position is None


def test_turns(_the_snake, snake, monkeypatch):
    """Запретить разворот и два последовательных поворота за один тик."""
    game = _the_snake
    pg = game.pygame
    keys = [pg.K_LEFT, pg.K_UP, pg.K_DOWN]
    events = [pg.event.Event(pg.KEYDOWN, key=key) for key in keys]
    monkeypatch.setattr(pg.event, 'get', lambda: events)
    assert game.handle_keys(snake)
    snake.update_direction()
    assert snake.direction == game.UP
    assert snake.next_direction is None


def test_self_collision(_the_snake, monkeypatch):
    """Провести змейку по квадрату до самоукуса в основном цикле."""
    game = _the_snake
    snake = game.Snake()
    snake.positions = [(80, 80), (80, 60), (100, 60), (100, 80), (120, 80)]
    snake.length = len(snake.positions)
    apple = game.Apple()
    apple.position = (0, 0)
    monkeypatch.setattr(game, 'Snake', lambda: snake)
    monkeypatch.setattr(game, 'Apple', lambda positions: apple)
    steps = iter([True, False])
    monkeypatch.setattr(game, 'handle_keys', lambda obj: next(steps))
    monkeypatch.setattr(game.pygame, 'quit', lambda: None)
    game.main()
    assert snake.positions == [game.CENTER]
    assert snake.length == 1
    assert apple.position not in snake.positions
