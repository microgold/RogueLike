#!/usr/bin/env python3
"""Consolidated runnable code for Chapter 9: Gold and Experience."""

import random
import os

WIDTH = 40
HEIGHT = 20
SCORE_FILE = "high_scores.txt"


class Tile:
    def __init__(self, symbol, walkable):
        self.symbol = symbol
        self.walkable = walkable


WALL = Tile('#', walkable=False)
FLOOR = Tile('.', walkable=True)
STAIRS_DOWN = Tile('>', walkable=True)


def create_empty_map(width, height):
    return [[WALL for _ in range(width)] for _ in range(height)]


def attacker_name(entity):
    return "You" if isinstance(entity, Player) else entity.name


def defender_name(entity):
    return "you" if isinstance(entity, Player) else entity.name


def attack(attacker, defender):
    hit_roll = random.randint(1, 20)

    if hit_roll <= 2:
        return f"{attacker_name(attacker)} swings and completely misses.", None

    damage = random.randint(1, attacker.attack)
    defender.hp -= damage

    message = f"{attacker_name(attacker)} hits {defender_name(defender)} for {damage} damage."
    killed = None

    if defender.hp <= 0:
        defender.alive = False
        message += f" {defender_name(defender)} falls."
        killed = defender

    return message, killed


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


def save_score(depth, gold):
    with open(SCORE_FILE, "a") as f:
        f.write(f"{depth},{gold}\n")


def load_high_score():
    if not os.path.exists(SCORE_FILE):
        return 0, 0

    best_depth = 0
    best_gold = 0

    with open(SCORE_FILE) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split(',')
            if len(parts) == 2:
                depth, gold = int(parts[0]), int(parts[1])
            else:
                depth, gold = int(parts[0]), 0
            if depth > best_depth:
                best_depth = depth
                best_gold = gold

    return best_depth, best_gold


def render_map(game_map, player, monsters, items=None):
    if items is None:
        items = []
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


XP_THRESHOLDS = [0, 50, 120, 220, 350, 520, 750]


def xp_for_next_level(level):
    if level < len(XP_THRESHOLDS):
        return XP_THRESHOLDS[level]
    return XP_THRESHOLDS[-1] + (level - len(XP_THRESHOLDS) + 1) * 300


def check_level_up(player):
    if player.xp >= xp_for_next_level(player.level):
        player.level += 1
        player.max_hp += 5
        player.hp = player.max_hp
        player.attack += 1
        print(
            f"You reached level {player.level}! Max HP up to {player.max_hp}, Attack up to {player.attack}.")


class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.hp = 20
        self.max_hp = 20
        self.attack = 4
        self.alive = True
        self.depth = 1
        self.gold = 0
        self.xp = 0
        self.level = 1


class Monster:
    def __init__(self, x, y, name, symbol, hp, attack, xp, gold_range):
        self.x = x
        self.y = y
        self.name = name
        self.symbol = symbol
        self.hp = hp
        self.max_hp = hp
        self.attack = attack
        self.alive = True
        self.xp = xp
        self.gold_range = gold_range


class Item:
    def __init__(self, x, y, name, symbol, effect):
        self.x = x
        self.y = y
        self.name = name
        self.symbol = symbol
        self.effect = effect


MONSTER_TYPES = [
    {'name': 'Giant Rat',  'symbol': 'r', 'hp': 6,
        'attack': 2, 'xp': 5,  'gold': (1, 4)},
    {'name': 'Goblin',     'symbol': 'g', 'hp': 10,
        'attack': 3, 'xp': 10, 'gold': (3, 8)},
    {'name': 'Skeleton',   'symbol': 's', 'hp': 14,
        'attack': 4, 'xp': 15, 'gold': (5, 12)},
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


def spawn_monsters(rooms, player_start_room, spawn_chance, depth=1):
    monsters = []

    for room in rooms:
        if room is player_start_room:
            continue

        if random.random() < spawn_chance:
            template = random.choice(MONSTER_TYPES)
            x, y = room.center()
            scaled_hp = template['hp'] + (depth - 1) * 2
            scaled_attack = template['attack'] + (depth - 1) // 2
            monster = Monster(x, y, template['name'], template['symbol'],
                              scaled_hp, scaled_attack,
                              template['xp'], template['gold'])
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


def place_stairs(game_map, rooms):
    last_room = rooms[-1]
    x, y = last_room.center()
    game_map[y][x] = STAIRS_DOWN
    return x, y


def generate_floor(width, height, depth):
    game_map = create_empty_map(width, height)
    rooms = generate_rooms(game_map, max_rooms=10, room_min_size=4, room_max_size=8,
                           map_width=width, map_height=height)
    connect_rooms(game_map, rooms)

    monsters = spawn_monsters(rooms, rooms[0], spawn_chance=min(
        0.5 + depth * 0.05, 0.9), depth=depth)
    items = spawn_items(rooms, rooms[0])
    stairs_x, stairs_y = place_stairs(game_map, rooms)

    return game_map, rooms, monsters, items, (stairs_x, stairs_y)


def monster_take_turn(monster, player):
    distance_x = player.x - monster.x
    distance_y = player.y - monster.y
    distance = abs(distance_x) + abs(distance_y)

    if distance == 1:
        message, _ = attack(monster, player)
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
        message, killed = attack(player, target)
        print(message)
        if killed:
            gold_dropped = random.randint(*killed.gold_range)
            player.gold += gold_dropped
            player.xp += killed.xp
            print(f"You find {gold_dropped} gold. (Total: {player.gold})")
            print(f"+{killed.xp} XP.")
            check_level_up(player)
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


def player_death_check(player):
    if player.hp <= 0:
        player.alive = False
        previous_best_depth, previous_best_gold = load_high_score()
        save_score(player.depth, player.gold)

        print("You have died.")
        print(
            f"You reached depth {player.depth}, level {player.level}, carrying {player.gold} gold.")

        if player.depth > previous_best_depth:
            print("That's a new personal best!")
        else:
            print(
                f"Your best run reached depth {previous_best_depth} with {previous_best_gold} gold.")

        return True
    return False


def game_loop(player, width, height):
    game_map, rooms, monsters, items, stairs = generate_floor(
        width, height, player.depth)
    player.x, player.y = rooms[0].center()

    while player.alive:
        render_map(game_map, player, monsters, items)
        print(
            f"HP: {player.hp}/{player.max_hp}  Level: {player.level}  XP: {player.xp}/{xp_for_next_level(player.level)}")
        print(f"Depth: {player.depth}  Gold: {player.gold}")

        move = get_player_input()

        if move == 'quit':
            print("You retreat from the dungeon. Coward.")
            break

        dx, dy = move
        if dx != 0 or dy != 0:
            try_move(player, game_map, monsters, items, dx, dy)

        if player_death_check(player):
            break

        for monster in monsters:
            if monster.alive:
                monster_take_turn(monster, player)

        if player_death_check(player):
            break

        if (player.x, player.y) == stairs:
            player.depth += 1
            print(f"You descend to depth {player.depth}...")
            game_map, rooms, monsters, items, stairs = generate_floor(
                width, height, player.depth)
            player.x, player.y = rooms[0].center()


def show_title_screen():
    print("=" * 40)
    print("           THE DEEPER DOWN")
    print("        A Python Roguelike")
    print("=" * 40)
    print()
    print("Move with w/a/s/d. Walk into monsters to fight them.")
    print("Find the > to descend. Death is permanent.")
    print()
    input("Press Enter to descend into the dungeon...")


def main():
    show_title_screen()
    player = Player(0, 0)
    game_loop(player, WIDTH, HEIGHT)


if __name__ == "__main__":
    main()
