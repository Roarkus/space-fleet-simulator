"""
Spacecraft definitions for the 3D Space Fleet Simulator.
Handles individual vessel properties, movement rules, and beam interactions.
"""
from typing import List, Optional, Union

class Spacecraft:
    """Base class representing a general vessel in the fleet."""
    def __init__(self, x: int, y: int, z: int, fleet: str, heading: str = "North"):
        self.x = x
        self.y = y
        self.z = z
        self.fleet = fleet
        self.heading = heading
        self.designation = ""

    def rotate_vessel(self, rotation_type: str) -> None:
        """Rotates the spacecraft clockwise (C) or anti-clockwise (A)."""
        compass = ["North", "East", "South", "West"]
        idx = compass.index(self.heading)
        if rotation_type == 'C':
            self.heading = compass[(idx + 1) % 4]
        else:
            self.heading = compass[(idx - 1) % 4]

    def process_beam_impact(self, beam_data: List[Union[int, str]]) -> None:
        """Processes the physics of an ion beam hitting this vessel."""
        pass

    def __str__(self) -> str:
        return f"({self.designation},{self.fleet})"


class CommandShip(Spacecraft):
    """The core of the fleet. If this is destroyed, the game is lost."""
    def __init__(self, x: int, y: int, z: int, fleet: str, heading: str):
        super().__init__(x, y, z, fleet, heading)
        self.designation = "♚"

    def process_beam_impact(self, beam_data: List[Union[int, str]]) -> None:
        if beam_data[3] == "Up":
            beam_data[3] = "Absorbed"
        else:
            beam_data[3] = "Fleet Beta Wins" if self.fleet == "A" else "Fleet Alpha Wins"

    def __str__(self) -> str:
        symbol = "♚" if self.fleet == "A" else "♔"
        return f"({symbol},{self.fleet})"


class BeamEmitter(Spacecraft):
    """Fires the primary ion beam. Cannot be destroyed."""
    def __init__(self, x: int, y: int, z: int, fleet: str, heading: str):
        super().__init__(x, y, z, fleet, heading)
        self.designation = "▲"

    def process_beam_impact(self, beam_data: List[Union[int, str]]) -> None:
        beam_data[3] = "Absorbed"

    def __str__(self) -> str:
        symbols = {"North": "▲", "South": "▼", "West": "◀", "East": "▶"}
        return f"({symbols.get(self.heading)},{self.fleet})"


class ReflectorShield(Spacecraft):
    """Deflects incoming beams at a 90-degree angle."""
    def __init__(self, x: int, y: int, z: int, fleet: str, heading: str):
        super().__init__(x, y, z, fleet, heading)
        self.designation = "└"

    def process_beam_impact(self, beam_data: List[Union[int, str]]) -> None:
        inc = beam_data[3]
        if self.heading == "South" and inc in ["West", "North"]:
            beam_data[3] = "East" if inc == "North" else "South"
        elif self.heading == "West" and inc in ["East", "North"]:
            beam_data[3] = "West" if inc == "North" else "South"
        elif self.heading == "East" and inc in["West", "South"]:
            beam_data[3] = "East" if inc == "South" else "North"
        elif self.heading == "North" and inc in ["East", "South"]:
            beam_data[3] = "North" if inc == "East" else "West"
        else:
            beam_data[3] = "Hull_Breach"

    def __str__(self) -> str:
        symbols = {"East": "└", "West": "┐", "North": "┘", "South": "┌"}
        return f"({symbols.get(self.heading)},{self.fleet})"


class EnergyBarrier(Spacecraft):
    """Absorbs beams hitting its front, but is destroyed from other angles."""
    def __init__(self, x: int, y: int, z: int, fleet: str, heading: str):
        super().__init__(x, y, z, fleet, heading)
        self.designation = "△"

    def process_beam_impact(self, beam_data: List[Union[int, str]]) -> None:
        inc = beam_data[3]
        if inc == "Up":
            beam_data[3] = "Absorbed"
        elif (inc == "North" and self.heading == "South") or \
             (inc == "South" and self.heading == "North") or \
             (inc == "West" and self.heading == "East") or \
             (inc == "East" and self.heading == "West"):
            beam_data[3] = "Absorbed"
        else:
            beam_data[3] = "Hull_Breach"

    def __str__(self) -> str:
        symbols = {"North": "△", "South": "▽", "West": "◁", "East": "▷"}
        return f"({symbols.get(self.heading)},{self.fleet})"


class PhaseShifter(Spacecraft):
    """Can swap positions with other vessels and deflect beams."""
    def __init__(self, x: int, y: int, z: int, fleet: str, heading: str):
        super().__init__(x, y, z, fleet, heading)
        self.designation = "╄"

    def process_beam_impact(self, beam_data: List[Union[int, str]]) -> None:
        inc = beam_data[3]
        if inc in ["Up", "Down"]:
            beam_data[3] = "Hull_Breach"
        elif self.heading in ["North", "South"]:
            deflections = {"South": "West", "North": "East", "West": "South", "East": "North"}
            beam_data[3] = deflections.get(inc, inc)
        elif self.heading in ["East", "West"]:
            deflections = {"South": "East", "North": "West", "West": "North", "East": "South"}
            beam_data[3] = deflections.get(inc, inc)

    def __str__(self) -> str:
        symbols = {"East": "╄", "West": "╅", "North": "╃", "South": "╆"}
        return f"({symbols.get(self.heading)},{self.fleet})"


class AscensionRelay(Spacecraft):
    """Warps an incoming beam to the spatial layer above."""
    def __init__(self, x: int, y: int, z: int, fleet: str, heading: str):
        super().__init__(x, y, z, fleet, heading)
        self.designation = "⬆"

    def process_beam_impact(self, beam_data: List[Union[int, str]]) -> None:
        inc = beam_data[3]
        if inc == "Down":
            beam_data[3] = self.heading
        elif (self.heading == "North" and inc == "South") or \
             (self.heading == "East" and inc == "West") or \
             (self.heading == "South" and inc == "North") or \
             (self.heading == "West" and inc == "East"):
            beam_data[3] = "Up"
        else:
            beam_data[3] = "Hull_Breach"

    def __str__(self) -> str:
        symbols = {"North": "⬆", "South": "⬇", "West": "⬅", "East": "➡"}
        return f"({symbols.get(self.heading)},{self.fleet})"


class DescensionRelay(Spacecraft):
    """Warps an incoming beam to the spatial layer below."""
    def __init__(self, x: int, y: int, z: int, fleet: str, heading: str):
        super().__init__(x, y, z, fleet, heading)
        self.designation = "⇧"

    def process_beam_impact(self, beam_data: List[Union[int, str]]) -> None:
        inc = beam_data[3]
        if inc == "Up":
            beam_data[3] = self.heading
        elif (self.heading == "North" and inc == "South") or \
             (self.heading == "East" and inc == "West") or \
             (self.heading == "South" and inc == "North") or \
             (self.heading == "West" and inc == "East"):
            beam_data[3] = "Down"
        else:
            beam_data[3] = "Hull_Breach"

    def __str__(self) -> str:
        symbols = {"North": "⇧", "South": "⇩", "West": "⇦", "East": "⇨"}
        return f"({symbols.get(self.heading)},{self.fleet})"