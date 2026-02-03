from flask import Flask, render_template, request, jsonify
from train_model import form_input, has_wasabi_from_inputs

import torch
from model import Reinforce2P
from move import Move, SushiGo, parse_move
from game import Game
import numpy as np


model = Reinforce2P()
state_dict = torch.load("model.pth", weights_only=True)
model.load_state_dict(state_dict)
model.eval()
app = Flask(__name__)


game: Game = None
prev_move = None


def make_sushi_go(p1_hand, p2_hand, p1_table, p2_table):
    p1_hand[11]   = 0  # no putting down chopsticks
    p1_table[11] -= 1
    input_one = form_input(p1_hand, p2_hand, p1_table, p2_table, is_chopsticks=True)

    probs_one = model(input_one)
    move_one_idx = torch.argmax(probs_one).item()

    if move_one_idx == 12:
        move_one = make_sushi_go(p1_hand.copy(), p2_hand, p1_table.copy(), p2_table)
    else:
        wasabi = has_wasabi_from_inputs(input_one[0])
        move_one = Move(move_one_idx, on_wasabi=wasabi)
        p1_hand[move_one_idx]  -= 1
        p1_table[move_one_idx] += 1
        if wasabi and move_one_idx in {6, 7, 8}:
            p1_table[10] -= 1

    input_two = form_input(p1_hand, p2_hand, p1_table, p2_table, is_chopsticks=False)
    probs_two = model(input_two)

    move_two_idx = torch.argmax(probs_two).item()
    if move_two_idx == 12:
        move_two = make_sushi_go(p1_hand.copy(), p2_hand, p1_table.copy(), p2_table)
    else:
        move_two = Move(move_two_idx, on_wasabi=has_wasabi_from_inputs(input_two[0]))

    return SushiGo(move_one, move_two)


def make_move(p1_hand, p2_hand, p1_table, p2_table):
    global prev_move
    move_input = form_input(p1_hand, p2_hand, p1_table, p2_table)
    probs = model(move_input)
    move_idx = torch.argmax(probs).item()

    if move_idx == 12:
        result = make_sushi_go(p1_hand.copy(), p2_hand.copy(), p1_table.copy(), p2_table.copy())
    else:
        result = Move(move_idx, on_wasabi=has_wasabi_from_inputs(move_input[0]))

    prev_move = result
    return result

@app.route('/setHand', methods=["POST"])
def set_hand():
    global game
    data = request.get_json()
    cards = data['cards']
    player = data['player']

    cards = np.array(cards, dtype=np.float32)
    if player == 1:
        game = Game(p1_cards=cards, p2_cards=np.zeros_like(cards, dtype=np.float32))
    else:
        game.p1_cards = cards
        print(game.p1_cards)
        print(game.p2_cards)

    p1_cards, p2_cards = game.get_hand()
    p1_table, p2_table = game.get_table()
    this_move = make_move(p1_cards.copy(), p2_cards.copy(), p1_table.copy(), p2_table.copy()).to_list()

    game.update_count += 1
    return jsonify({
        "status": "success",
        "move": this_move
    })


@app.route('/move', methods=["POST"])
def move():
    data = request.get_json()
    move_str = data['move']
    move_list = [x.strip() for x in move_str.split(',')]
    opp_move = parse_move(move_list)

    assert prev_move is not None
    if game.update_count == 1:
        game.move(prev_move, opp_move)
        return jsonify({
            "status": "success",
        })
    else:
        game.move(prev_move, opp_move)
        p1_hand, p2_hand = game.get_hand()
        p1_table, p2_table = game.get_table()

        print(p1_hand)
        print(p2_hand)
        print(p1_table)
        print(p2_table)

        this_move = make_move(p1_hand, p2_hand, p1_table, p2_table).to_list()

        return jsonify({
            "status": "success",
            "move": this_move
        })

@app.route('/')
def index():
    return render_template("index.html")


if __name__ == '__main__':
    app.run(debug=True)
