"""Model construction and weight helpers for the semifl experiments."""
from __future__ import annotations

import math

import numpy as np
import torch
from torch import nn

from .types import Weights


def _cnn_3x32(num_classes: int) -> nn.Module:
    return nn.Sequential(
        nn.Conv2d(3, 32, kernel_size=3, padding=1),
        nn.ReLU(),
        nn.MaxPool2d(2),
        nn.Conv2d(32, 64, kernel_size=3, padding=1),
        nn.ReLU(),
        nn.MaxPool2d(2),
        nn.Conv2d(64, 64, kernel_size=3, padding=1),
        nn.ReLU(),
        nn.MaxPool2d(2),
        nn.Flatten(),
        nn.Linear(64 * 4 * 4, 32),
        nn.ReLU(),
        nn.Linear(32, num_classes),
    )


def _cnn_1x8(num_classes: int) -> nn.Module:
    return nn.Sequential(
        nn.Conv2d(1, 16, kernel_size=3, padding=1),
        nn.ReLU(),
        nn.MaxPool2d(2),
        nn.Conv2d(16, 32, kernel_size=3, padding=1),
        nn.ReLU(),
        nn.MaxPool2d(2),
        nn.Flatten(),
        nn.Linear(32 * 2 * 2, num_classes),
    )


def _cnn_other(channels: int, num_classes: int) -> nn.Module:
    return nn.Sequential(
        nn.Conv2d(channels, 8, kernel_size=3, padding=1),
        nn.ReLU(),
        nn.Conv2d(8, 16, kernel_size=3, padding=1),
        nn.ReLU(),
        nn.AdaptiveAvgPool2d((2, 2)),
        nn.Flatten(),
        nn.Linear(16 * 2 * 2, num_classes),
    )


def build_model(input_shape, num_classes: int) -> nn.Module:
    """Build the model for a data shape; construction does not touch the global RNG."""
    shape = tuple(int(d) for d in input_shape)
    classes = int(num_classes)
    # Module constructors draw their default initialization from the global RNG.
    # Restore it so building a model cannot affect another client's result.
    rng_state = torch.get_rng_state()
    try:
        if shape == (1, 28, 28):
            from common.model import cnn
            return cnn(classes)
        if len(shape) == 3:
            if shape == (3, 32, 32):
                return _cnn_3x32(classes)
            if shape == (1, 8, 8):
                return _cnn_1x8(classes)
            return _cnn_other(shape[0], classes)
        if len(shape) == 1:
            return nn.Sequential(
                nn.Flatten(),
                nn.Linear(shape[0], 64),
                nn.ReLU(),
                nn.Linear(64, classes),
            )
        raise ValueError(f"unsupported input_shape {shape!r}")
    finally:
        torch.set_rng_state(rng_state)


def get_weights(model: nn.Module) -> Weights:
    """Return a float32 copy of every parameter, keyed by parameter name."""
    with torch.no_grad():
        return {
            name: np.array(param.detach().cpu().numpy(), dtype=np.float32, copy=True)
            for name, param in model.named_parameters()
        }


def set_weights(model: nn.Module, w: Weights) -> None:
    """Copy weights into the model without aliasing the input arrays."""
    with torch.no_grad():
        for name, param in model.named_parameters():
            param.copy_(torch.as_tensor(w[name], dtype=param.dtype, device=param.device))


def init_weights(input_shape, num_classes: int, seed: int) -> Weights:
    """Deterministic initialization equivalent to PyTorch's default reset."""
    model = build_model(input_shape, num_classes)
    generator = torch.Generator(device="cpu")
    generator.manual_seed(int(seed) % (2**63))
    initialized = set()
    with torch.no_grad():
        for module in model.modules():
            if not isinstance(module, (nn.Conv1d, nn.Conv2d, nn.Linear)):
                continue
            weight = module.weight
            fan_in = weight.size(1) * int(np.prod(weight.shape[2:]))
            bound = 1.0 / math.sqrt(fan_in) if fan_in > 0 else 0.0
            weight.uniform_(-bound, bound, generator=generator)
            initialized.add(id(weight))
            if module.bias is not None:
                module.bias.uniform_(-bound, bound, generator=generator)
                initialized.add(id(module.bias))
        for _, param in model.named_parameters():
            if id(param) not in initialized:
                bound = 1.0 / math.sqrt(max(1, param.numel()))
                param.uniform_(-bound, bound, generator=generator)
    return get_weights(model)
