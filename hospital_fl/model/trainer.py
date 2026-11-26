"""Local training and evaluation. Pure functions over (model, arrays, cfg).

Training adds the FedProx proximal term mu/2 * ||w - w_global||^2, where
w_global is the model as received at the start of the round. With mu = 0 the
term vanishes and this is plain FedAvg local training.
"""
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

OPTIMIZERS = {"adam": torch.optim.Adam, "sgd": torch.optim.SGD}


def _loader(x: np.ndarray, y: np.ndarray, batch_size: int, shuffle: bool) -> DataLoader:
    dataset = TensorDataset(torch.from_numpy(x), torch.from_numpy(y))
    return DataLoader(dataset, batch_size=batch_size, shuffle=shuffle)


def proximal_term(model: nn.Module, anchor: list[torch.Tensor], mu: float) -> torch.Tensor:
    """mu/2 * squared distance between current weights and the round's start."""
    distance = sum(((p - a) ** 2).sum() for p, a in zip(model.parameters(), anchor))
    return 0.5 * mu * distance


def train(model: nn.Module, x: np.ndarray, y: np.ndarray, cfg: dict) -> float:
    """Run local_epochs of training; return mean data loss of the last epoch."""
    tr = cfg["train"]
    optimizer = OPTIMIZERS[tr["optimizer"]](model.parameters(), lr=tr["learning_rate"])
    loss_fn = nn.BCEWithLogitsLoss()
    loader = _loader(x, y, tr["batch_size"], shuffle=True)
    anchor = [p.detach().clone() for p in model.parameters()]
    mu = float(tr.get("proximal_mu", 0.0))
    model.train()
    last_loss = 0.0
    for _ in range(tr["local_epochs"]):
        last_loss = _epoch(model, loader, optimizer, loss_fn, anchor, mu)
    return last_loss


def _epoch(model, loader, optimizer, loss_fn, anchor, mu) -> float:
    total = 0.0
    for xb, yb in loader:
        optimizer.zero_grad()
        data_loss = loss_fn(model(xb), yb)
        (data_loss + proximal_term(model, anchor, mu)).backward()
        optimizer.step()
        total += data_loss.item() * len(yb)
    return total / len(loader.dataset)


@torch.no_grad()
def evaluate(model: nn.Module, x: np.ndarray, y: np.ndarray, shift: float = 0.0) -> dict:
    """Loss and accuracy on the given arrays; `shift` is added to every logit
    (the label-shift prior correction, 0 when disabled)."""
    model.eval()
    logits = model(torch.from_numpy(x)) + shift
    loss = nn.BCEWithLogitsLoss()(logits, torch.from_numpy(y)).item()
    preds = (logits > 0).float().numpy()
    return {"loss": loss, "accuracy": float((preds == y).mean())}
