"""
Handles the 3D grid and spatial coordinate logic for the fleet simulator.
"""
from typing import List, Optional, TextIO, Union
from spacecraft import (CommandShip, BeamEmitter, ReflectorShield,
                        EnergyBarrier, PhaseShifter, AscensionRelay, DescensionRelay)


class SectorGrid:
    """Manages the 3D environment where the space fleets engage."""

    def __init__(self, cols: int, rows: int, layers: int):
        self.cols = cols
        self.rows = rows
        self.layers = layers
        # Construct 3D Matrix: [Z-layer][Y-row][X-col]
        self.matrix = [[[None for _ in range(cols)] for _ in range(rows)] for _ in range(layers)]

    def deploy_vessel(self, z: int, y: int, x: int, char_type: str, fleet: str) -> None:
        """Translates configuration symbols into Spacecraft objects."""
        if char_type in ["♚", "♔"]:
            self.matrix[z][y][x] = CommandShip(x, y, z, fleet, "North")
        elif char_type in ["▲", "▼", "◀", "▶"]:
            heading = {"▲": "North", "▼": "South", "◀": "West", "▶": "East"}[char_type]
            self.matrix[z][y][x] = BeamEmitter(x, y, z, fleet, heading)
        elif char_type in ["┐", "└", "┘", "┌"]:
            heading = {"└": "East", "┐": "West", "┘": "North", "┌": "South"}[char_type]
            self.matrix[z][y][x] = ReflectorShield(x, y, z, fleet, heading)
        elif char_type in ["△", "▽", "◁", "▷"]:
            heading = {"△": "North", "▽": "South", "◁": "West", "▷": "East"}[char_type]
            self.matrix[z][y][x] = EnergyBarrier(x, y, z, fleet, heading)
        elif char_type in ["╄", "╃", "╅", "╆"]:
            heading = {"╄": "East", "╅": "West", "╃": "North", "╆": "South"}[char_type]
            self.matrix[z][y][x] = PhaseShifter(x, y, z, fleet, heading)
        elif char_type in ["⬅", "➡", "⬆", "⬇"]:
            heading = {"⬆": "North", "⬇": "South", "⬅": "West", "➡": "East"}[char_type]
            self.matrix[z][y][x] = AscensionRelay(x, y, z, fleet, heading)
        elif char_type in ["⇦", "⇧", "⇨", "⇩"]:
            heading = {"⇧": "North", "⇩": "South", "⇦": "West", "⇨": "East"}[char_type]
            self.matrix[z][y][x] = DescensionRelay(x, y, z, fleet, heading)

    def relocate_vessel(self, source: List[int], target: List[int]) -> None:
        """Executes spatial translation of a vessel."""
        temp = self.matrix[target[2]][target[1]][target[0]]
        self.matrix[target[2]][target[1]][target[0]] = self.matrix[source[2]][source[1]][source[0]]
        self.matrix[source[2]][source[1]][source[0]] = temp

    def initialize_beam(self, fleet: str) -> Optional[List[Union[int, str]]]:
        """Finds the fleet's emitter and returns the initial beam vector [Z, Y, X, Heading]."""
        for y in range(self.rows):
            for x in range(self.cols):
                vessel = self.matrix[0][y][x]
                if vessel and isinstance(vessel, BeamEmitter) and vessel.fleet == fleet:
                    return [0, int(y), int(x), vessel.heading]
        return None

    def export_sector_state(self, file: TextIO) -> None:
        """Writes the current 3D spatial matrix to an output log."""
        for z in range(self.layers):
            file.write(f"Spatial Layer {z}:\n")
            for y in range(self.rows):
                for x in range(self.cols):
                    vessel = self.matrix[z][y][x]
                    if vessel:
                        file.write(str(vessel))
                    else:
                        file.write("(.,N)")

                    if x < (self.cols - 1):
                        file.write(" ")
                file.write("\n")
            file.write("\n")