"""Station, river and low contextual silhouettes. No additional map area."""

from mesh import box
from belfast import belfast


def watercraft():

    belfast()
    for x, y, f in [
        (-512, -116, -0.14),
        (-133, -273, -0.24),
        (92, -327, -0.32),
        (417, -314, -0.43),
        (-665, -167, -0.29),
    ]:
        box(x, y, -6, 24, 5, 1.1, 14, 0, f)
        box(x, y, -4.9, 18, 4.8, 2.1, 35, 0, f)
        box(x, y, -2.8, 18.8, 5.2, 0.24, 13, 0, f)
        box(x, y, -2.56, 8, 3.8, 0.6, 17, 0, f)
