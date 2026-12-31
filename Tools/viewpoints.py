"""Rebuild the off-map directory. Tab order within each place follows its architectural studies."""

import importlib
import json

from mesh import root


def group(name, source, which=slice(None), *extra):
    records = importlib.import_module(source).CAMERAS
    return name, (
        list(records[which])
        if isinstance(which, slice)
        else [records[i] for i in which]
    ) + list(extra)


def shop(name, x, y, u, v):
    return (name, (x, y, 1.94), (u, v, 2.7), 59)


def directory():
    return [
        group(
            "Kilburn",
            "kilburn",
            slice(None),
            shop("Kilburn shopfronts", -7876.51, 3546.44, -7875.77, 3535.65),
            *group("", "casements", [0])[1],
            *group("", "corner")[1],
            *group("", "kilnrow")[1],
        ),
        group("Camden Town", "camden"),
        group(
            "Lord’s Cricket Ground",
            "lords",
            slice(None),
            *group("", "parkborders", [0, 1])[1],
        ),
        group("St Pancras", "pancras", slice(0, 5), *group("", "standard")[1]),
        group(
            "King’s Cross", "pancras", slice(5, None), *group("", "casements", [1])[1]
        ),
        group(
            "Emirates Stadium",
            "arsenal",
            slice(None),
            shop("Holloway Road", -1530.507, 4247.069, -1540.337, 4251.929),
        ),
        group(
            "Hackney Empire",
            "localities",
            [0, 1, 2, 3],
            *group("", "picturehouse")[1],
            *group("", "parkborders", [3])[1],
        ),
        group("Brick Lane", "brick_lane"),
        group("London Stadium", "stratford", slice(0, 5)),
        group("Aquatics Centre & Orbit", "stratford", slice(5, None)),
        group(
            "Canary Wharf",
            "canary",
            slice(0, 5),
            *group("", "marsh")[1],
            *group("", "eastbank", [0, 1, 2])[1],
        ),
        group(
            "South Dock",
            "canary",
            slice(5, None),
            *group("", "wardian")[1],
            *group("", "quayside")[1],
            *group("", "bankquay")[1],
            *group("", "eastbank", [3, 4, 5, 6, 7])[1],
        ),
        group("The O2", "dome"),
        group(
            "Royal Naval College",
            "greenwich",
            [0, 1, 2, 3, 7],
            *group("", "parkborders", [4])[1],
            *group("", "ranger")[1],
            *group("", "casements", [2])[1],
            *group("", "parkrow")[1],
        ),
        group("Cutty Sark", "greenwich", [4, 5, 6, 8]),
        group(
            "Battersea Power Station",
            "battersea",
            slice(None),
            *group("", "parkborders", [2])[1],
        ),
        group(
            "The Oval",
            "oval",
            slice(None),
            *group("", "casements", [3])[1],
            *group("", "prima")[1],
            *group("", "ovalvillage")[1],
            *group("", "villagegardens")[1],
        ),
        group(
            "Brixton",
            "brixton",
            slice(None),
            *group("", "stockwell", [0, 1, 2])[1],
            *group("", "stockedge")[1],
            *group("", "casements", [4])[1],
        ),
        group(
            "Electric Avenue", "localities", slice(4, None), *group("", "electric")[1]
        ),
        group(
            "Brockwell Park",
            "brockwell",
            slice(None),
            *group("", "parkside", [0, 1, 2, 3])[1],
            *group("", "parkborders", [5, 6])[1],
            *group("", "casements", [5, 6])[1],
            *group("", "brixton_beach")[1],
            *group("", "dulwich")[1],
        ),
        group("Wimbledon Centre Court", "wimbledon", slice(0, 6)),
        group(
            "All England Club",
            "wimbledon",
            slice(6, None),
            *group("", "parkside", [4, 5, 6, 7])[1],
        ),
        group("Loftus Road", "loftus"),
        group(
            "Craven Cottage",
            "fulham",
            slice(None),
            *group("", "stevenage")[1],
            *group("", "fulhamstreets")[1],
        ),
        group(
            "Stamford Bridge",
            "chelsea",
            slice(None),
            shop("Fulham Road", -8040.05, -3497.13, -8029.93, -3493.31),
        ),
        group(
            "Barnes & Hammersmith",
            "barnes",
            slice(None),
            *group("", "bridges", [3, 5, 7, 6])[1],
        ),
        group("Albert Bridge", "bridges", [0, 1, 4, 8]),
        group("Chelsea Bridge", "bridges", [2, 9]),
        group("Vauxhall & Lambeth", "bridges", [10, 11], *group("", "vauxhall")[1]),
        group(
            "Portobello Road",
            "portobello",
            slice(None),
            *group("", "parkborders", [7])[1],
            *group("", "dutch")[1],
        ),
        group("Nine Elms & Pimlico", "embassy", slice(None), *group("", "pimlico")[1]),
        group(
            "Blackfriars",
            "blackfriars",
            slice(None),
            *group("", "bankside")[1],
            *group("", "wharf")[1],
        ),
    ]


def run():
    p = root / "Sources/Render.swift"
    s = p.read_text()
    a = s.index("// Begin generated borough views")
    b = s.index("// End generated borough views")
    rows = [
        "// Begin generated borough views",
        "let boroughs: [(name:String, views:[Site])] = [",
    ]

    def q(v):
        return json.dumps(v, ensure_ascii=False)

    def coord(v):
        return "V(" + ", ".join(str(round(a, 4)) for a in v) + ")"

    groups = directory()
    assert len(groups) == 32
    for label, cam in groups:
        assert len(cam)
        rows.append("    (" + q(label) + ", [")
        for title, pos, target, fov in cam:
            rows.append(
                "        Site("
                + q(title)
                + ", "
                + coord(pos)
                + ", "
                + coord(target)
                + ", "
                + str(fov)
                + "),"
            )
        rows.append("    ]),")
    rows.append("]")
    p.write_text(s[:a] + "\n".join(rows) + "\n" + s[b:])
    print(len(groups), "groups and", sum(len(x[1]) for x in groups), "new cameras")


if __name__ == "__main__":
    run()
