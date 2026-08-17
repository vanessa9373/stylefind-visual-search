"""Image embedding extraction.

This module deliberately ships a classical computer-vision embedding
(color histogram + edge-density texture proxy) rather than a deep model.
That is a documented, honest trade-off for this repository — see
docs/model-card.md — not a stand-in that's meant to look like OpenCLIP.

`Embedder` is the swap point: a production deployment would replace
`ClassicalCVEmbedder` with an OpenCLIP (or similar) adapter behind the same
`embed(image) -> np.ndarray` interface. Nothing else in the pipeline
(index, rerank, API) needs to change to make that swap.
"""
from __future__ import annotations

from typing import Protocol

import numpy as np
from PIL import Image

COLOR_BINS = 16
EMBEDDING_DIM = COLOR_BINS * 3 + 2  # RGB histograms + mean edge density + brightness


class Embedder(Protocol):
    dim: int

    def embed(self, image: Image.Image) -> np.ndarray: ...


class ClassicalCVEmbedder:
    """Color-histogram + texture-proxy embedding. No trained weights,
    no GPU, no download — runs anywhere numpy/Pillow run.
    """

    dim = EMBEDDING_DIM

    def embed(self, image: Image.Image) -> np.ndarray:
        arr = np.asarray(image.convert("RGB"), dtype=np.float32) / 255.0

        hist_parts = []
        for channel in range(3):
            hist, _ = np.histogram(arr[:, :, channel], bins=COLOR_BINS, range=(0.0, 1.0))
            hist_parts.append(hist.astype(np.float32))
        color_hist = np.concatenate(hist_parts)
        color_hist = color_hist / (color_hist.sum() + 1e-8)

        gray = arr.mean(axis=2)
        gx = np.abs(np.diff(gray, axis=1)).mean()
        gy = np.abs(np.diff(gray, axis=0)).mean()
        edge_density = np.array([(gx + gy) / 2.0], dtype=np.float32)
        brightness = np.array([gray.mean()], dtype=np.float32)

        vec = np.concatenate([color_hist, edge_density, brightness]).astype(np.float32)
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec
