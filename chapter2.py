#!/usr/bin/env python3
"""Consolidated runnable code for Chapter 2: The Map."""

WIDTH = 40
HEIGHT = 20


class Tile:
    def __init__(self, symbol, walkable):
        self.symbol = symbol
        self.walkable = walkable


WALL = Tile('#', walkable=False)
FLOOR = Tile('.', walkable=True)


def create_empty_map(width, height):
    return [[WALL for _ in range(width)] for _ in range(height)]


def render_map(game_map):
    for row in game_map:
        line = ''.join(tile.symbol for tile in row)
        print(line)


def carve_room(game_map, x1, y1, x2, y2):
    for y in range(y1, y2):
        for x in range(x1, x2):
            game_map[y][x] = FLOOR


def main():
    game_map = create_empty_map(WIDTH, HEIGHT)
    carve_room(game_map, 5, 5, 15, 10)
    render_map(game_map)


if __name__ == "__main__":
    main()
