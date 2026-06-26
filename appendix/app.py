import gradio as gr
from rogue_final import (
    WIDTH, HEIGHT,
    Player,
    generate_floor,
    find_available_player_spawn,
    try_move,
    monster_take_turn,
    player_death_check,
    generate_dungeon_name,
)
DUNGEON_CSS = """
#dungeon-output textarea {
    font-family: Consolas, "Courier New", monospace !important;
    font-variant-ligatures: none;
    letter-spacing: 0;
    line-height: 1.15;
    white-space: pre;
}
"""

def render_to_string(game_map, player, monsters, items):
    monster_positions = {(m.x, m.y): m.symbol for m in monsters if m.alive}
    item_positions = {(i.x, i.y): i.symbol for i in items}

    lines = []
    for y, row in enumerate(game_map):
        line = ""
        for x, tile in enumerate(row):
            if x == player.x and y == player.y:
                line += "@"
            elif (x, y) in monster_positions:
                line += monster_positions[(x, y)]
            elif (x, y) in item_positions:
                line += item_positions[(x, y)]
            else:
                line += tile.symbol
        lines.append(line)

    return "\n".join(lines)


def start_game():
    player = Player(0, 0)
    game_map, rooms, monsters, items, stairs = generate_floor(
        WIDTH, HEIGHT, player.depth)
    player.x, player.y = find_available_player_spawn(game_map, rooms)
    messages = []

    state = {
        "player": player,
        "game_map": game_map,
        "rooms": rooms,
        "monsters": monsters,
        "items": items,
        "stairs": stairs,
        "messages": messages,
    }

    return draw(state), state


def draw(state):
    player = state["player"]
    text = render_to_string(
        state["game_map"],
        player,
        state["monsters"],
        state["items"],
    )
    text += f"\n\nHP: {player.hp}/{player.max_hp}  Depth: {player.depth}"

    for message in state["messages"]:
        text += f"\n{message}"

    return text


def take_turn(command, state):
    if state is None:
        return start_game()

    player = state["player"]
    messages = []
    state["messages"] = messages

    command = command.strip().lower()
    directions = {
        "w": (0, -1),
        "a": (-1, 0),
        "s": (0, 1),
        "d": (1, 0),
    }

    if command in directions and player.alive:
        dx, dy = directions[command]
        try_move(
            player,
            state["game_map"],
            state["monsters"],
            state["items"],
            dx,
            dy,
            messages,
        )

        if player.invisible_turns > 0:
            player.invisible_turns -= 1
            if player.invisible_turns == 0:
                messages.append(
                    "You reappear. Hope the monsters weren't paying attention.")

        if not player_death_check(player):
            for monster in state["monsters"]:
                if monster.alive:
                    monster_take_turn(monster, player, messages)

        if player_death_check(player):
            messages.append(
                "You have died. Refresh or press New Game to play again.")
            return draw(state), state

        if (player.x, player.y) == state["stairs"]:
            player.depth += 1
            name = generate_dungeon_name()
            messages.append(
                f"You descend into {name} (depth {player.depth})...")
            game_map, rooms, monsters, items, stairs = generate_floor(
                WIDTH, HEIGHT, player.depth)
            player.x, player.y = find_available_player_spawn(game_map, rooms)

            state.update({
                "game_map": game_map,
                "rooms": rooms,
                "monsters": monsters,
                "items": items,
                "stairs": stairs,
            })

    return draw(state), state


with gr.Blocks(css=DUNGEON_CSS) as demo:
    gr.Markdown("# The Deeper Down")

    state = gr.State()
    output_box = gr.Textbox(
        lines=24,
        label="Dungeon",
        interactive=False,
        elem_id="dungeon-output",
    )
    command_box = gr.Textbox(label="Command (w/a/s/d)",
                             placeholder="Enter move...")
    new_game = gr.Button("New Game")

    demo.load(start_game, outputs=[output_box, state])
    new_game.click(start_game, outputs=[output_box, state])
    command_box.submit(take_turn, inputs=[
                       command_box, state], outputs=[output_box, state])
    command_box.submit(lambda: "", outputs=command_box)

demo.launch()
