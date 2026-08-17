"""Synthetic product catalog generator.

Generates procedural images (no external dataset, no scraped or licensed
product photos) so the pipeline can be demonstrated end-to-end without any
data-provenance concerns. Each "product" is a simple shape drawn in a
category-appropriate color palette.
"""
from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass, field

from PIL import Image, ImageDraw

CATEGORIES = ["dress", "shoes", "bag", "jacket", "hat"]

# Rough per-category color palettes so items in the same category are
# visually related to each other, which is what makes nearest-neighbor
# search over the embeddings meaningful for the demo.
_PALETTES: dict[str, list[tuple[int, int, int]]] = {
    "dress": [(200, 30, 90), (220, 80, 130), (150, 20, 70)],
    "shoes": [(40, 40, 40), (90, 60, 30), (20, 20, 20)],
    "bag": [(120, 80, 40), (160, 120, 60), (90, 60, 20)],
    "jacket": [(30, 60, 120), (50, 90, 160), (20, 40, 90)],
    "hat": [(180, 160, 40), (200, 190, 100), (150, 130, 20)],
}

_SHAPES: dict[str, str] = {
    "dress": "triangle",
    "shoes": "ellipse",
    "bag": "rectangle",
    "jacket": "rectangle",
    "hat": "ellipse",
}


@dataclass
class Product:
    id: str
    category: str
    color_name: str
    price: float
    image: Image.Image = field(repr=False)

    def to_metadata(self) -> dict:
        return {
            "id": self.id,
            "category": self.category,
            "color_name": self.color_name,
            "price": self.price,
        }


def _draw_shape(draw: ImageDraw.ImageDraw, shape: str, size: int, color: tuple[int, int, int]) -> None:
    pad = size // 6
    box = (pad, pad, size - pad, size - pad)
    if shape == "ellipse":
        draw.ellipse(box, fill=color)
    elif shape == "rectangle":
        draw.rectangle(box, fill=color)
    else:
        draw.polygon([(size / 2, pad), (size - pad, size - pad), (pad, size - pad)], fill=color)


def generate_catalog(n_items: int, size: int = 64, seed: int = 42) -> list[Product]:
    """Generate `n_items` synthetic products spread evenly across categories.

    Deterministic given `seed`, so tests and the demo index are reproducible.
    """
    rng = random.Random(seed)
    products: list[Product] = []
    for i in range(n_items):
        category = CATEGORIES[i % len(CATEGORIES)]
        palette = _PALETTES[category]
        color = palette[rng.randrange(len(palette))]
        # Small per-item jitter so items in the same category aren't identical.
        def _jitter(c: int) -> int:
            return max(0, min(255, c + rng.randint(-15, 15)))

        color = tuple(_jitter(c) for c in color)

        img = Image.new("RGB", (size, size), (245, 245, 245))
        draw = ImageDraw.Draw(img)
        _draw_shape(draw, _SHAPES[category], size, color)

        item_id = hashlib.sha1(f"{category}-{i}-{seed}".encode()).hexdigest()[:10]
        price = round(rng.uniform(15, 250), 2)
        color_name = f"rgb{color}"
        products.append(Product(id=item_id, category=category, color_name=color_name, price=price, image=img))
    return products
