translation = [
    'TEM',
    'SAS',
    'DUM',
    '3MR',
    '2MR',
    '1MR',
    'SAL',
    'SQD',
    'EGG',
    'PUD',
    'WAS',
    'CHP'
]


class Move:
    def __init__(self, card, on_wasabi=False):
        self.card = card
        self.on_wasabi = on_wasabi

    def __repr__(self):
        return f"Move({self.card}, {self.on_wasabi})"

    def to_list(self):
        if self.on_wasabi:
            return [f"{translation[self.card]}_"]
        else:
            return [translation[self.card]]

class SushiGo:
    def __init__(self, move1, move2):
        self.move1 = move1
        self.move2 = move2

    def __repr__(self):
        return f"SushiGo({self.move1}, {self.move2})"

    def to_list(self):
        move_1_list = self.move1.to_list()
        move_2_list = self.move2.to_list()
        return move_1_list + move_2_list


def parse_move(move_list):
    this_move = move_list[0]
    if this_move[-1] == '_':
        this_move = this_move[:-1]
        wasabi = True
    else:
        wasabi = False

    this_move_obj = Move(translation.index(this_move), wasabi)
    if len(move_list) == 1:
        return this_move_obj
    else:
        return SushiGo(this_move_obj, parse_move(move_list[1:]))
