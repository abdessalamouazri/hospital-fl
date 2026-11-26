"""Conditional variational autoencoder for one hospital's encoded rows.

x (standardised inputs) and the label y go into the encoder, which returns the
mean and log-variance of a small latent code z. The decoder maps (z, y) back to
x. Training minimises reconstruction error + KL(q(z|x,y) || N(0, I)). Sampling
draws z ~ N(0, I) for a chosen label, decodes it and adds the decoder's residual
noise (per-column std of x - decode(mu) on the training rows), so synthetic rows
spread like real ones instead of sitting on the decoder's mean.
"""
import torch
from torch import nn


class CVAE(nn.Module):
    def __init__(self, n_features: int, latent: int, hidden: int):
        super().__init__()
        self.latent = latent
        self.encoder = nn.Sequential(nn.Linear(n_features + 1, hidden), nn.ReLU(), nn.Linear(hidden, 2 * latent))
        self.decoder = nn.Sequential(nn.Linear(latent + 1, hidden), nn.ReLU(), nn.Linear(hidden, n_features))
        self.register_buffer("noise", torch.ones(n_features))  # residual std per column, set by fit()

    def encode(self, x: torch.Tensor, y: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        return self.encoder(torch.cat([x, y[:, None]], dim=1)).chunk(2, dim=1)  # (mu, logvar)

    def decode(self, z: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
        return self.decoder(torch.cat([z, y[:, None]], dim=1))

    def forward(self, x: torch.Tensor, y: torch.Tensor):
        mu, logvar = self.encode(x, y)
        z = mu + torch.randn_like(mu) * torch.exp(0.5 * logvar)
        return self.decode(z, y), mu, logvar


def loss(recon: torch.Tensor, x: torch.Tensor, mu: torch.Tensor, logvar: torch.Tensor) -> torch.Tensor:
    """Mean over the batch of (squared reconstruction error + KL divergence)."""
    rec = ((recon - x) ** 2).sum(dim=1)
    kl = -0.5 * (1 + logvar - mu ** 2 - logvar.exp()).sum(dim=1)
    return (rec + kl).mean()


def fit(x, y, params: dict, seed: int) -> tuple[CVAE, list[float]]:
    """Train on standardised rows x with labels y; return the model and the loss per epoch."""
    torch.manual_seed(seed)
    xt, yt = torch.as_tensor(x, dtype=torch.float32), torch.as_tensor(y, dtype=torch.float32)
    model = CVAE(xt.shape[1], int(params["latent"]), int(params["hidden"]))
    optimizer = torch.optim.Adam(model.parameters(), lr=float(params["learning_rate"]))
    batch, history = int(params["batch_size"]), []
    for _ in range(int(params["epochs"])):
        order, total = torch.randperm(len(xt)), 0.0
        for start in range(0, len(xt), batch):
            idx = order[start:start + batch]
            optimizer.zero_grad()
            recon, mu, logvar = model(xt[idx], yt[idx])
            value = loss(recon, xt[idx], mu, logvar)
            value.backward()
            optimizer.step()
            total += value.item() * len(idx)
        history.append(total / len(xt))
    with torch.no_grad():
        model.noise = (xt - model.decode(model.encode(xt, yt)[0], yt)).std(dim=0)
    return model, history


@torch.no_grad()
def sample(model: CVAE, y, seed: int):
    """One standardised row per requested label: decode(z ~ N(0, I)) + residual noise."""
    torch.manual_seed(seed)
    yt = torch.as_tensor(y, dtype=torch.float32)
    mean = model.decode(torch.randn(len(yt), model.latent), yt)
    return (mean + torch.randn_like(mean) * model.noise).numpy()
