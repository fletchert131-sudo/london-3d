"""The two sides of Kilburn High Road at the Kiln and Buckley Road."""

import buckley
import campbell
import even
import kiln_end
import kiln_pair
import kiln_road
import medical

SECTIONS = (kiln_pair, buckley, kiln_road, medical, campbell, even, kiln_end)
EXCLUDE = set().union(
    *(section.EXCLUDE for section in SECTIONS if section is not kiln_road)
)
CAMERAS = [pose for section in SECTIONS for pose in section.CAMERAS]


def run():
    for section in SECTIONS:
        section.run()
