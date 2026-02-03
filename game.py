import numpy as np
from utils import CARD_TYPE_COUNT
from move import SushiGo, Move

import random


class Game:
    TEMPURA_COUNT = 14
    SASHIMI_COUNT = 14
    DUMPLING_COUNT = 14
    MAKI_2_ROLLS_COUNT = 12
    MAKI_3_ROLLS_COUNT = 8
    MAKI_1_ROLL_COUNT = 6
    SALMON_COUNT = 10
    SQUID_COUNT = 5
    EGG_COUNT = 5
    PUDDING_COUNT = 10
    WASABI_COUNT = 6
    CHOPSTICKS_COUNT = 4

    total_arr = [TEMPURA_COUNT, SASHIMI_COUNT, DUMPLING_COUNT, MAKI_2_ROLLS_COUNT, MAKI_3_ROLLS_COUNT,
                 MAKI_1_ROLL_COUNT, SALMON_COUNT, SQUID_COUNT, EGG_COUNT, PUDDING_COUNT, WASABI_COUNT, CHOPSTICKS_COUNT]

    def __init__(self, p1_cards=None, p2_cards=None):
        self.deck = self.generate_deck()

        if p1_cards is None:
            self.p1_cards = convert_to_count(self.deck[:10])
        else:
            self.p1_cards = p1_cards

        if p2_cards is None:
            self.p2_cards = convert_to_count(self.deck[10:20])
        else:
            self.p2_cards = p2_cards

        self.p1_table = get_empty_hand()
        self.p2_table = get_empty_hand()

        # only useful for real app, ignore when training
        self.update_count = 0

    def is_game_over(self):
        return self.p1_cards.sum() == 0 and self.p2_cards.sum() == 0

    def get_hand(self):
        return self.p1_cards, self.p2_cards

    def get_table(self):
        return self.p1_table, self.p2_table

    def move(self, p1_move, p2_move):
        self.resolve_move(p1_move, self.p1_cards, self.p1_table)
        self.resolve_move(p2_move, self.p2_cards, self.p2_table)
        self.p1_cards, self.p2_cards = self.p2_cards, self.p1_cards

    def resolve_move(self, move, cards_arr, table_arr):
        if type(move) == Move:
            cards_arr[move.card] -= 1
            if move.on_wasabi:
                table_arr[move.card] += 3  # i.e. adding this card 3 times as wasabi triples
                table_arr[10] -= 1
            else:
                table_arr[move.card] += 1
        elif type(move) == SushiGo:
            self.resolve_move(move.move1, cards_arr, table_arr)
            self.resolve_move(move.move2, cards_arr, table_arr)
            cards_arr[11] += 1
            table_arr[11] -= 1
        else:
            raise ValueError(f"Invalid move: {move}")

    def generate_deck(self):
        deck = []
        for idx, count in enumerate(self.total_arr):
            deck.extend([idx] * count)

        random.shuffle(deck)
        return deck

    def calculate_score(self):
        p1_static = get_static_points(self.p1_table)
        p2_static = get_static_points(self.p2_table)
        p1_maki = get_maki_sum(self.p1_table)
        p2_maki = get_maki_sum(self.p2_table)

        if p1_maki > p2_maki:
            p1_score = p1_static + 6
            p2_score = p2_static + 3
        elif p2_maki > p1_maki:
            p1_score = p1_static + 3
            p2_score = p2_static + 6
        else:
            p1_score = p1_static + 3
            p2_score = p2_static + 3

        return p1_score, p2_score


def get_maki_sum(hand):
    return 2 * hand[3] + 3 * hand[4] + hand[5]


def convert_to_count(cards):
    result = get_empty_hand()
    for card in cards:
        result[card] += 1
    return result

def get_static_points(hand):
    dumpling_score = {
        0: 0,
        1: 1,
        2: 3,
        3: 6,
        4: 10,
        5: 15
    }

    tempura = hand[0] // 2 * 3
    sashimi = hand[1] // 3 * 10
    dumpling = dumpling_score.get(hand[2], 15)
    salmon = 2 * hand[6]
    squid = 3 * hand[7]
    egg = hand[8]

    return tempura + sashimi + dumpling + salmon + squid + egg


def get_empty_hand():
    return np.zeros(CARD_TYPE_COUNT)
