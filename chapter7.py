#!/usr/bin/env python3
"""Consolidated runnable code for Chapter 7: Loot and progression."""

import random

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


def attacker_name(entity):
    return "You" if isinstance(entity, Player) else entity.name


def defender_name(entity):
    return "you" if isinstance(entity, Player) else entity.name


def attack(attacker, defender):
    hit_roll = random.randint(1, 20)

    if hit_roll <= 2:
        return f"{attacker_name(attacker)} swings and completely misses."

    damage = random.randint(1, attacker.attack)
    defender.hp -= damage

    message = f"{attacker_name(attacker)} hits {defender_name(defender)} for {damage} damage."

    if defender.hp <= 0:
        defender.alive = False
        message += f" {defender_name(defender)} falls."

    return message


def heal_effect(player, amount):
    def apply(player):
        player.hp = min(player.max_hp, player.hp + amount)
        return f"You feel better. Healed {amount} HP."
    return apply


def attack_boost_effect(player, amount):
    def apply(player):
        player.attack += amount
        return f"Your weapon feels sharper. Attack increased by {amount}."
    return apply


def render_map(game_map, player, monsters, items):
    monster_positions = {(m.x, m.y): m.symbol for m in monsters if m.alive}
    item_positions = {(i.x, i.y): i.symbol for i in items}

    for y, row in enumerate(game_map):
        line = ''
        for x, tile in enumerate(row):
            if x == player.x and y == player.y:
                line += '@'
            elif (x, y) in monster_positions:
                line += monster_positions[(x, y)]
            elif (x, y) in item_positions:
                line += item_positions[(x, y)]
            else:
                line += tile.symbol
        print(line)


def carve_room(game_map, x1, y1, x2, y2):
    for y in range(y1, y2):
        for x in range(x1, x2):
            game_map[y][x] = FLOOR


class Room:
    def __init__(self, x, y, width, height):
        self.x1 = x
        self.y1 = y
        self.x2 = x + width
        self.y2 = y + height

    def center(self):
        center_x = (self.x1 + self.x2) // 2
        center_y = (self.y1 + self.y2) // 2
        return center_x, center_y

    def intersects(self, other):
        return (
            self.x1 <= other.x2 and self.x2 >= other.x1 and
            self.y1 <= other.y2 and self.y2 >= other.y1
        )


class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.hp = 20
        self.max_hp = 20
        self.attack = 4
        self.alive = True


class Monster:
    def __init__(self, x, y, name, symbol, hp, attack):
        self.x = x
        self.y = y
        self.name = name
        self.symbol = symbol
        self.hp = hp
        self.max_hp = hp
        self.attack = attack
        self.alive = True


class Item:
    def __init__(self, x, y, name, symbol, effect):
        self.x = x
        self.y = y
        self.name = name
        self.symbol = symbol
        self.effect = effect


MONSTER_TYPES = [
    {'name': 'Giant Rat', 'symbol': 'r', 'hp': 6, 'attack': 2},
    {'name': 'Goblin', 'symbol': 'g', 'hp': 10, 'attack': 3},
    {'name': 'Skeleton', 'symbol': 's', 'hp': 14, 'attack': 4},
]


ITEM_TYPES = [
    {'name': 'Health Potion', 'symbol': '!',
        'effect': lambda: heal_effect(None, 8)},
    {'name': 'Whetstone', 'symbol': '/',
        'effect': lambda: attack_boost_effect(None, 1)},
]


def generate_rooms(game_map, max_rooms, room_min_size, room_max_size, map_width, map_height):
    rooms = []

    for _ in range(max_rooms):
        width = random.randint(room_min_size, room_max_size)
        height = random.randint(room_min_size, room_max_size)
        x = random.randint(1, map_width - width - 1)
        y = random.randint(1, map_height - height - 1)

        new_room = Room(x, y, width, height)

        if any(new_room.intersects(other) for other in rooms):
            continue

        carve_room(game_map, new_room.x1, new_room.y1,
                   new_room.x2, new_room.y2)
        rooms.append(new_room)

    return rooms


def carve_horizontal_corridor(game_map, x1, x2, y):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        game_map[y][x] = FLOOR


def carve_vertical_corridor(game_map, y1, y2, x):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        game_map[y][x] = FLOOR


def connect_rooms(game_map, rooms):
    for i in range(1, len(rooms)):
        prev_x, prev_y = rooms[i - 1].center()
        curr_x, curr_y = rooms[i].center()

        if random.random() < 0.5:
            carve_horizontal_corridor(game_map, prev_x, curr_x, prev_y)
            carve_vertical_corridor(game_map, prev_y, curr_y, curr_x)
        else:
            carve_vertical_corridor(game_map, prev_y, curr_y, prev_x)
            carve_horizontal_corridor(game_map, prev_x, curr_x, curr_y)


def spawn_monsters(rooms, player_start_room, spawn_chance=0.7):
    monsters = []

    for room in rooms:
        if room is player_start_room:
            continue

        if random.random() < spawn_chance:
            template = random.choice(MONSTER_TYPES)
            x, y = room.center()
            monster = Monster(x, y, template['name'], template['symbol'],
                              template['hp'], template['attack'])
            monsters.append(monster)

    return monsters


def spawn_items(rooms, player_start_room, spawn_chance=0.5):
    items = []

    for room in rooms:
        if room is player_start_room:
            continue

        if random.random() < spawn_chance:
            template = random.choice(ITEM_TYPES)
            x, y = room.center()
            x += random.randint(-1, 1)
            y += random.randint(-1, 1)
            item = Item(x, y, template['name'],
                        template['symbol'], template['effect'])
            items.append(item)

    return items


def monster_take_turn(monster, player):
    distance_x = player.x - monster.x
    distance_y = player.y - monster.y
    distance = abs(distance_x) + abs(distance_y)

    if distance == 1:
        message = attack(monster, player)
        print(message)
        return

    if distance > 8:
        return

    dx = (distance_x > 0) - (distance_x < 0)
    dy = (distance_y > 0) - (distance_y < 0)

    if dx != 0 and dy != 0:
        if random.random() < 0.5:
            dx = 0
        else:
            dy = 0

    monster.x += dx
    monster.y += dy


def try_move(player, game_map, monsters, items, dx, dy):
    new_x = player.x + dx
    new_y = player.y + dy

    target = next((m for m in monsters if m.alive and m.x ==
                  new_x and m.y == new_y), None)
    if target:
        message = attack(player, target)
        print(message)
        return True

    if game_map[new_y][new_x].walkable:
        player.x = new_x
        player.y = new_y

        item = next((i for i in items if i.x == new_x and i.y == new_y), None)
        if item:
            apply_fn = item.effect()
            message = apply_fn(player)
            print(f"You found a {item.name}! {message}")
            items.remove(item)

        return True

    return False


def get_player_input():
    move = input("Move (w/a/s/d), or q to quit: ").strip().lower()

    directions = {
        'w': (0, -1),
        's': (0, 1),
        'a': (-1, 0),
        'd': (1, 0),
    }

    if move == 'q':
        return 'quit'

    return directions.get(move, (0, 0))


def game_loop(player, game_map, monsters, items):
    while player.alive:
        render_map(game_map, player, monsters, items)
        print(f"HP: {player.hp}/{player.max_hp}")

        move = get_player_input()

        if move == 'quit':
            print("You retreat from the dungeon. Coward.")
            break

        dx, dy = move
        if dx != 0 or dy != 0:
            try_move(player, game_map, monsters, items, dx, dy)

        if player.hp <= 0:
            player.alive = False
            print("You have died.")
            break

        for monster in monsters:
            if monster.alive:
                monster_take_turn(monster, player)

        if player.hp <= 0:
            player.alive = False
            print("You have died.")
            break


def main():
    game_map = create_empty_map(WIDTH, HEIGHT)
    rooms = generate_rooms(game_map, max_rooms=10, room_min_size=4, room_max_size=8,
                           map_width=WIDTH, map_height=HEIGHT)
    connect_rooms(game_map, rooms)

    start_x, start_y = rooms[0].center()
    player = Player(start_x, start_y)
    monsters = spawn_monsters(rooms, rooms[0])
    items = spawn_items(rooms, rooms[0])

    game_loop(player, game_map, monsters, items)


if __name__ == "__main__":
    main()
