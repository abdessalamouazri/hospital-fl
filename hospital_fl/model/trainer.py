"""Local training and evaluation. Pure functions over (model, arrays, cfg)."""
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

OPTIMIZERS = {"adam": torch.optim.Adam, "sgd": torch.optim.SGD}


def _loader(x: np.ndarray, y: np.ndarray, batch_size: int, shuffle: bool) -> DataLoader:
    dataset = TensorDataset(torch.from_numpy(x), torch.from_numpy(y))
    return DataLoader(dataset, batch_size=batch_size, shuffle=shuffle)


def train(model: nn.Module, x: np.ndarray, y: np.ndarray, cfg: dict) -> float:
    """Run local_epochs of training; return mean loss of the last epoch."""
    tr = cfg["train"]
    optimizer = OPTIMIZERS[tr["optimizer"]](model.parameters(), lr=tr["learning_rate"])
    loss_fn = nn.BCEWithLogitsLoss()
    loader = _loader(x, y, tr["batch_size"], shuffle=True)
    model.train()
    last_loss = 0.0
    for _ in range(tr["local_epochs"]):
        last_loss = _epoch(model, loader, optimizer, loss_fn)
    return last_loss


def _epoch(model, loader, optimizer, loss_fn) -> float:
    total = 0.0
    for xb, yb in loader:
        optimizer.zero_grad()
        loss = loss_fn(model(xb), yb)
        loss.backward()
        optimizer.step()
        total += loss.item() * len(yb)
    return total / len(loader.dataset)


@torch.no_grad()
def evaluate(model: nn.Module, x: np.ndarray, y: np.ndarray) -> dict:
    """Return loss and accuracy on the given arrays."""
    model.eval()
    logits = model(torch.from_numpy(x))
    loss = nn.BCEWithLogitsLoss()(logits, torch.from_numpy(y)).item()
    preds = (logits > 0).float().numpy()
    return {"loss": loss, "accuracy": float((preds == y).mean())}
