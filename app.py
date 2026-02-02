from flask import Flask, render_template, request, jsonify
import torch
from model import Reinforce2P
from game import Game
import numpy as np


model = Reinforce2P()
state_dict = torch.load("model.pth", weights_only=True)
model.load_state_dict(state_dict)
model.eval()
app = Flask(__name__)


p1_cards = None
p2_cards = None


@app.route('/setHand', methods=["POST"])
def set_hand():
    data = request.get_json()
    cards = data['cards']
    player = data['player']

    cards = np.array(cards, dtype=np.float32)
    print(cards)

    if player == 1:
        p1_cards = cards
    else:
        p2_cards = cards

    return jsonify({
        "status": "success"
    })


@app.route('/move', methods=["POST"])
def move():
    data = request.get_json()
    move_idx = data['move']


@app.route('/')
def index():
    return render_template("index.html")


if __name__ == '__main__':
    app.run(debug=True)
