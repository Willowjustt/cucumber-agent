"""Custom P3/P5 pooled-feature head used by the CrossLevel checkpoint."""
import torch
from torch import nn


class CrossLevelClassify(nn.Module):
    export = False

    def __init__(self, original_head, shallow_channels=128):
        super().__init__()
        self.conv = original_head.conv
        self.pool = original_head.pool
        self.drop = original_head.drop
        self.deep_features = original_head.linear.in_features
        self.shallow_channels = shallow_channels
        old = original_head.linear
        self.linear = nn.Linear(
            self.deep_features + shallow_channels,
            old.out_features,
            bias=old.bias is not None,
        ).to(old.weight.device, old.weight.dtype)
        with torch.no_grad():
            self.linear.weight[:, : self.deep_features].copy_(old.weight)
            if old.bias is not None:
                self.linear.bias.copy_(old.bias)

    def forward(self, x):
        shallow, deep = x
        deep_vector = self.pool(self.conv(deep)).flatten(1)
        shallow_vector = self.pool(shallow).flatten(1)
        logits = self.linear(
            self.drop(torch.cat((deep_vector, shallow_vector), dim=1))
        )
        if self.training:
            return logits
        probabilities = logits.softmax(1)
        return probabilities if self.export else (probabilities, logits)
