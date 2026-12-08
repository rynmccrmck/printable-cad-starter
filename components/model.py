from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from build123d import Shape

PALETTE = {
    "black": "#252528",
    "grey": "#B5B5B5",
    "brown": "#A85E32",
    "white": "#F4EFDF",
    "red": "#C7473D",
    "blue": "#679BAF",
    "green": "#A7C6A2",
    "yellow": "#E8B741",
}


@dataclass(frozen=True)
class Body:
    name: str
    colour: str
    shape: "Shape"


def overlap(a, b):
    """Return exact-kernel common volume in cubic millimetres."""
    common = a.intersect(b)
    if common is None:
        return 0.0
    return sum(shape.volume for shape in common)
