"""Model the complete Bank junction in a frame aligned to the Royal Exchange."""

from math import atan2
from bank_forms import court
from bank_street import carriageway, in_patch, station_cut
from corners import bank_wall, corn_hill
from exchange import exchange
from forecourt import plaza
from omnibuses import london_bus

# The custom Exchange, Duke of Wellington and Cornhill corner replace these mapped blocks, alongside Mansion House No 1 Poultry and The Ned.
replaced = {367646970, 256568922, 209349341, 33695114, 143412191, 159646583}


def draw():
    exchange()
    carriageway()
    london_bus(court.child(-86.49, 27.01, atan2(16.8, -4.9), 0.093, 210), "141", "LONDON BRIDGE")
    london_bus(court.child(-73.03, -34.0, atan2(-12.1, 6.6), 0.093, 211), "21", "CALEDONIAN RD")
    plaza()
    corn_hill()
    bank_wall()
