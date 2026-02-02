class Move:
    def __init__(self, card, on_wasabi=False):
        self.card = card
        self.on_wasabi = on_wasabi

    def __repr__(self):
        return f"Move({self.card}, {self.on_wasabi})"

class SushiGo:
    def __init__(self, move1, move2):
        self.move1 = move1
        self.move2 = move2
