from game import Game
from model import Reinforce2P
import numpy as np

import torch
import torch.optim as optim
from torch.distributions import Categorical

import matplotlib.pyplot as plt
from tqdm import tqdm


import random
from move import Move, SushiGo


DEVICE = "cpu"


def random_selection(hand):
    probs = hand / hand.sum()
    return np.random.choice(len(hand), p=probs)


def get_table_input(table):
    return np.array([
        table[0],    # tempura
        table[1],    # sashimi
        table[2],    # dumpling
        2 * table[3] + 3 * table[4] + table[5],    # maki rolls sum
        table[10],   # wasabi
        table[11],   # chopsticks
    ], dtype=np.float32)


def build_sushi_go_move(idx1, idx2, has_wasabi_1, has_wasabi_2):
    if isinstance(idx1, int):
        move_1 = build_move_from_idx(idx1, has_wasabi_1)
    else:
        move_1 = build_sushi_go_move(idx1[0], idx1[1], has_wasabi_1[0], has_wasabi_1[1])

    if isinstance(idx2, int):
        move_2 = build_move_from_idx(idx2, has_wasabi_2)
    else:
        move_2 = build_sushi_go_move(idx2[0], idx2[1], has_wasabi_2[0], has_wasabi_2[1])

    return SushiGo(move_1, move_2)


def build_move_from_idx(idx, has_wasabi):
    if 6 <= idx <= 8:
        return Move(idx, has_wasabi)
    else:
        return Move(idx, False)


def form_input(my_hand, opponent_hand, my_table, opponent_table, is_chopsticks=False):
    res = np.zeros(37, dtype=np.float32)
    res[:12]   = my_hand
    res[12:24] = opponent_hand
    res[24: 30] = get_table_input(my_table)
    res[30:36] = get_table_input(opponent_table)
    res[36] = int(is_chopsticks)

    res.resize(1, 37)

    return torch.tensor(res, dtype=torch.float32, device=DEVICE)


def has_wasabi_from_inputs(inputs):
    return inputs[28] > 0


def update_wasabi(initial_wasabi, action_idx):
    if isinstance(action_idx, int):
        if action_idx in {6, 7, 8}:
            second_wasabi = max(0, initial_wasabi - 1)
        elif action_idx == 10:
            second_wasabi = initial_wasabi + 1
        else:
            second_wasabi = initial_wasabi
        return second_wasabi
    else:
        return update_wasabi(initial_wasabi[1], action_idx[1])


def handle_sushi_go(policy_network, my_hand, opponent_hand, my_table, opponent_table):
    my_hand_copy = my_hand.copy()
    my_table_copy = my_table.copy()

    # remove chopsticks from my_table
    my_hand_copy[11] = 0   # no putting down another chopsticks when activating sushi go
    my_table_copy[11] -= 1

    first_wasabi = int(my_table_copy[10])

    first_input = form_input(my_hand_copy, opponent_hand, my_table_copy, opponent_table, is_chopsticks=True)
    first_probs = policy_network(first_input)
    first_dist = Categorical(probs = first_probs)
    first_action = first_dist.sample()
    first_log_p = first_dist.log_prob(first_action)
    first_action_idx = first_action.item()

    if first_action_idx == 12:
        first_action_idx, first_log_p, first_wasabi = handle_sushi_go(policy_network, my_hand_copy, opponent_hand, my_table_copy, opponent_table)
    else:
        my_hand_copy[first_action_idx] -= 1
        my_table_copy[first_action_idx] += 1

    second_wasabi = update_wasabi(first_wasabi, first_action_idx)

    second_input = form_input(my_hand_copy, opponent_hand, my_table_copy, opponent_table, is_chopsticks=False)
    second_probs = policy_network(second_input)
    second_dist = Categorical(probs = second_probs)
    second_action = second_dist.sample()
    second_log_p = second_dist.log_prob(second_action)
    second_action_idx = second_action.item()

    if second_action_idx == 12:
        second_action_idx, second_log_p, second_wasabi = handle_sushi_go(policy_network, my_hand_copy, opponent_hand, my_table_copy, opponent_table)
    else:
        my_hand_copy[second_action_idx] -= 1
        my_table_copy[second_action_idx] += 1

    return [first_action_idx, second_action_idx], [first_log_p, second_log_p], [first_wasabi, second_wasabi]


def append_ps(ps_list, ps):
    for p in ps:
        if isinstance(p, list):
            append_ps(ps_list, p)
        else:
            ps_list.append(p)


def train_model(policy_network, optimizer):
    game = Game()

    p1_hand, p2_hand = game.get_hand()

    p1_log_ps = []
    p2_log_ps = []

    # make the first move randomly
    p1_move = random_selection(p1_hand)
    p2_move = random_selection(p2_hand)
    p1_move = Move(p1_move, False)
    p2_move = Move(p2_move, False)
    game.move(p1_move, p2_move)

    while not game.is_game_over():
        p1_hand, p2_hand = game.get_hand()
        p1_table, p2_table = game.get_table()

        p1_input = form_input(p1_hand, p2_hand, p1_table, p2_table)
        p2_input = form_input(p2_hand, p1_hand, p2_table, p1_table)

        p1_probs = policy_network(p1_input)
        p2_probs = policy_network(p2_input)

        dist_p1 = Categorical(probs=p1_probs)
        dist_p2 = Categorical(probs=p2_probs)

        action_p1 = dist_p1.sample()
        action_p2 = dist_p2.sample()

        p1_log_ps.append(dist_p1.log_prob(action_p1))
        p2_log_ps.append(dist_p2.log_prob(action_p2))

        action_p1_idx = action_p1.item()
        action_p2_idx = action_p2.item()

        if action_p1_idx == 12:
            actions, log_ps, wasabi = handle_sushi_go(policy_network, p1_hand, p2_hand, p1_table, p2_table)
            append_ps(p1_log_ps, log_ps)
            p1_move = build_sushi_go_move(actions[0], actions[1], wasabi[0], wasabi[1])
        else:
            p1_move = build_move_from_idx(action_p1_idx, has_wasabi_from_inputs(p1_input[0]))

        if action_p2_idx == 12:
            actions, log_ps, wasabi = handle_sushi_go(policy_network, p2_hand, p1_hand, p1_table, p2_table)
            append_ps(p2_log_ps, log_ps)
            p2_move = build_sushi_go_move(actions[0], actions[1], wasabi[0], wasabi[1])
        else:
            p2_move = build_move_from_idx(action_p2_idx, has_wasabi_from_inputs(p2_input[0]))

        game.move(p1_move, p2_move)

    p1_score, p2_score = game.calculate_score()

    p1_victory = p1_score > p2_score
    p1_reward = float(p1_victory) * 2 - 1
    p2_reward = -p1_reward

    loss = torch.zeros((), device=DEVICE)
    for log_p in p1_log_ps:
        loss += -log_p[0] * p1_reward

    for log_p in p2_log_ps:
        loss += -log_p[0] * p2_reward

    loss /= (len(p1_log_ps) + len(p2_log_ps))

    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

    return p1_score, p2_score


def main():
    mean_score = []
    score_diff = []
    iterations = 100000
    chunk_number = 100
    network = Reinforce2P()
    network.to(DEVICE)
    optimizer = optim.Adam(network.parameters(), lr=3e-4)
    for i in tqdm(range(iterations), desc="Training against itself"):
        p1_score, p2_score = train_model(network, optimizer)
        mean_score.append((p1_score + p2_score) / 2)
        score_diff.append(abs(p1_score - p2_score))

    torch.save(network.state_dict(), "model.pth")

    mean_score_plot = []
    score_diff_plot = []

    chunk_size = iterations // chunk_number
    for i in range(chunk_number):
        mean_score_plot.append(np.mean(mean_score[i * chunk_size: (i + 1) * chunk_size]))
        score_diff_plot.append(np.mean(score_diff[i * chunk_size: (i + 1) * chunk_size]))

    plt.plot(mean_score_plot)
    plt.show()

    plt.plot(score_diff_plot)
    plt.show()


if __name__ == "__main__":
    main()
