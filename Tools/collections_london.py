"""The sites use the same east/north survey frame as the City."""

from math import pi
from bank_forms import Frame
import bloomsbury, fortress, waterhouse

museum = Frame(-2947.39, 1057.26, pi / 2 + 0.607, key=52510)
natural = Frame(-6380.4, -1557.67, pi / 2 + 0.109, key=53010)
albert = Frame(-6449.33, -994.30, pi / 2 + 0.16, key=53510)
keep = Frame(584.66, -208.57, -0.0752, key=54010)
tate = Frame(-1029.12, -225.94, -0.08275, key=54510)


def draw():
    bloomsbury.museum(museum)
    waterhouse.natural(natural)
    waterhouse.albert(albert)
    fortress.white_tower(keep)
    fortress.tate(tate)
