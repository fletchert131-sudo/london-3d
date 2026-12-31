"""The fitted homes and road approach at the turn by St Mark’s."""

import prima_houses
import prima_road

CAMERAS = prima_road.CAMERAS + [
    row for row in prima_houses.CAMERAS if row[0] != "Offley Road"
]


def run():
    prima_road.run()
    prima_houses.run()
