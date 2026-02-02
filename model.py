import torch
import torch.nn as nn

from utils import CARD_TYPE_COUNT


class Reinforce2P(nn.Module):
    FUTURE_USE_CARD_COUNT = 6  # [Tempura, Sashimi, Dumpling, Maki Rolls Sum, Wasabi, Chopsticks]
    INPUT_LAYER = 2 * CARD_TYPE_COUNT + 2 * FUTURE_USE_CARD_COUNT + 1    # 2 * 12 + 2 * 6 + 1 = 37
    OUTPUT_LAYER = CARD_TYPE_COUNT + 1

    def __init__(self):
        super().__init__()
        self.model = nn.Sequential(
            nn.Linear(self.INPUT_LAYER, 24),
            nn.ReLU(),
            nn.Linear(24, 24),
            nn.ReLU(),
            nn.Linear(24, self.OUTPUT_LAYER),
        )
        self.softmax = nn.Softmax(dim=1)

    def forward(self, x):
        logits = self.model(x)
        masked_output = mask_output(x, logits)
        return self.softmax(masked_output)

def mask_output(inputs, outputs):
    mask = get_mask_from_input(inputs)
    masked_outputs = outputs + ((mask - 1) * 1e9)
    return masked_outputs

def get_mask_from_input(inputs):
    mask = torch.zeros(13, dtype=torch.float32, device=inputs.device)
    mask[:12] = inputs[0, :12] >= 1
    # can only sushigo if chopsticks on table AND at least 2 hand cards that aren't chopsticks
    has_chopsticks = inputs[0, 29] >= 1
    non_chopsticks = inputs[0, :12].sum() - inputs[0, 11]

    mask[12] = (has_chopsticks & (non_chopsticks >= 2)).float()
    assert mask.sum() > 0, "All actions masked — illegal state!"

    return mask
