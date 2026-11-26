"""Small MLP for binary classification. Shape comes from config only:
`model.hidden_units` is a list of hidden widths; [] gives logistic regression."""
import torch
from torch import nn


def _blocks(sizes: list[int], dropout: float) -> list[nn.Module]:
    """Linear -> ReLU -> Dropout for every consecutive pair of sizes."""
    return [m for a, b in zip(sizes, sizes[1:]) for m in (nn.Linear(a, b), nn.ReLU(), nn.Dropout(dropout))]


class HeartMLP(nn.Module):
    def __init__(self, n_features: int, hidden_units: list[int], dropout: float):
        super().__init__()
        sizes = [n_features, *hidden_units]
        self.net = nn.Sequential(*_blocks(sizes, dropout), nn.Linear(sizes[-1], 1))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x).squeeze(-1)  # raw logits


def build_model(n_features: int, cfg: dict) -> HeartMLP:
    torch.manual_seed(cfg["seed"])
    return HeartMLP(n_features, list(cfg["model"]["hidden_units"]), cfg["model"]["dropout"])


def parameter_count(n_features: int, hidden_units: list[int]) -> int:
    """Weights + biases of the dense stack, without building it."""
    sizes = [n_features, *hidden_units, 1]
    return sum(a * b + b for a, b in zip(sizes, sizes[1:]))


def describe(model: HeartMLP) -> dict:
    """Human-readable architecture summary for the report."""
    return {
        "layers": [str(layer) for layer in model.net],
        "parameters": sum(p.numel() for p in model.parameters()),
    }
