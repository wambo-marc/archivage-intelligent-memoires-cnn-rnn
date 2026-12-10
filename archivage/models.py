"""Model architectures required by the sprint brief."""

from __future__ import annotations

import re
from collections import Counter

import torch
from torch import nn
from torchvision.models import MobileNet_V3_Small_Weights, mobilenet_v3_small

PAD = "<pad>"
UNK = "<unk>"
LABELS = ("titre", "auteurs", "encadrants", "annee")
TOKEN_RE = re.compile(r"[\wÀ-ÿ]+", flags=re.UNICODE)


def tokenize(text: str) -> list[str]:
    return [token.casefold() for token in TOKEN_RE.findall(text or "")]


def build_vocab(texts: list[str], min_freq: int = 1) -> dict[str, int]:
    counts = Counter(token for text in texts for token in tokenize(text))
    vocab = {PAD: 0, UNK: 1}
    for token, count in sorted(counts.items()):
        if count >= min_freq and token not in vocab:
            vocab[token] = len(vocab)
    return vocab


def encode_text(text: str, vocab: dict[str, int], max_length: int = 256) -> tuple[list[int], int]:
    tokens = tokenize(text)[:max_length]
    ids = [vocab.get(token, vocab[UNK]) for token in tokens]
    length = max(1, len(ids))
    if not ids:
        ids = [vocab[UNK]]
    ids.extend([vocab[PAD]] * (max_length - len(ids)))
    return ids, length


class MobileNetPageClassifier(nn.Module):
    """MobileNetV3-small transfer classifier: memory vs other."""

    def __init__(self, *, pretrained: bool = True) -> None:
        super().__init__()
        weights = MobileNet_V3_Small_Weights.DEFAULT if pretrained else None
        self.backbone = mobilenet_v3_small(weights=weights)
        in_features = self.backbone.classifier[-1].in_features
        self.backbone.classifier[-1] = nn.Linear(in_features, 2)

    def forward(self, images: torch.Tensor) -> torch.Tensor:
        return self.backbone(images)


class TextGRUClassifier(nn.Module):
    """Bidirectional GRU classifier for OCR/transcription text."""

    def __init__(
        self,
        vocab_size: int,
        *,
        embedding_dim: int = 96,
        hidden_size: int = 128,
        dropout: float = 0.2,
    ) -> None:
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=0)
        self.gru = nn.GRU(
            embedding_dim,
            hidden_size,
            batch_first=True,
            bidirectional=True,
        )
        self.dropout = nn.Dropout(dropout)
        self.classifier = nn.Linear(hidden_size * 2, 2)

    def forward(self, tokens: torch.Tensor, lengths: torch.Tensor) -> torch.Tensor:
        embedded = self.embedding(tokens)
        packed = nn.utils.rnn.pack_padded_sequence(
            embedded,
            lengths.cpu(),
            batch_first=True,
            enforce_sorted=False,
        )
        _, hidden = self.gru(packed)
        features = torch.cat((hidden[-2], hidden[-1]), dim=1)
        return self.classifier(self.dropout(features))


class ZoneRegressor(nn.Module):
    """Lightweight fallback regressor for four normalized field boxes."""

    def __init__(self) -> None:
        super().__init__()
        self.features = mobilenet_v3_small(weights=None).features
        self.pool = nn.AdaptiveAvgPool2d(1)
        self.head = nn.Sequential(
            nn.Flatten(),
            nn.Linear(576, 128),
            nn.ReLU(),
            nn.Linear(128, 16),
            nn.Sigmoid(),
        )

    def forward(self, images: torch.Tensor) -> torch.Tensor:
        features = self.pool(self.features(images))
        return self.head(features).view(-1, 4, 4)
