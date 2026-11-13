"""Small MLP for binary classification. Shape comes from config only."""
import torch
from torch import nn


class HeartMLP(nn.Module):
    def __init__(self, n_features: int, hidden_units: int, dropout: float):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(n_features, hidden_units),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_units, 1),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x).squeeze(-1)  # raw logits


def build_model(n_features: int, cfg: dict) -> HeartMLP:
    torch.manual_seed(cfg["seed"])
    return HeartMLP(n_features, cfg["model"]["hidden_units"], cfg["model"]["dropout"])


def describe(model: HeartMLP) -> dict:
    """Human-readable architecture summary for the report."""
    return {
        "layers": [str(layer) for layer in model.net],
        "parameters": sum(p.numel() for p in model.parameters()),
    }
