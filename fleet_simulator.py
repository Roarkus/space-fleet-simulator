"""
Main Execution Engine for the Space Fleet Tactical Simulator.
Handles configuration parsing, command validation, and the core simulation loop.
"""
import re
import argparse
from pathlib import Path
from space_sector import SectorGrid

# Regex patterns for identifying fleet commands
CMD_PATTERN = r'^\((\d{1,2},\d{1,2},\d{1,2}\)(C|A|M\(\d{1,2},\d{1,2},\d{1,2}\))F?)$|q$'
CMD_FIRE = r'^\((\d{1,2},\d{1,2},\d{1,2}\)(C|A|M\(\d{1,2},\d{1,2},\d{1,2}\))F)|q$'


def switch_fleet(current_fleet: int) -> int:
    """Toggles active control between Fleet 1 (Alpha) and Fleet 2 (Beta)."""
    return 2 if current_fleet == 1 else 1


def advance_beam_vector(beam: list) -> None:
    """Calculates the next spatial coordinate for the traveling ion beam."""
    if beam[3] == "Up":
        beam[0] += 1
    elif beam[3] == "Down":
        beam[0] -= 1
    elif beam[3] == "North":
        beam[1] -= 1
    elif beam[3] == "South":
        beam[1] += 1
    elif beam[3] == "East":
        beam[2] += 1
    elif beam[3] == "West":
        beam[2] -= 1


def run_simulation(sector: SectorGrid, log_file) -> None:
    """Core game loop. Processes tactical inputs and beam physics."""
    active_fleet = 1
    phase_shifter_swaps = {"╄", "△", "└", "⬆", "⇧"}

    while True:
        fleet_id = 'A' if active_fleet == 1 else 'B'
        log_file.write(f"Fleet {active_fleet} awaiting command:\n")

        command_input = input()

        if command_input == "q":
            log_file.write("Simulation terminated via user quit protocol.\n")
            break

        if re.match(CMD_PATTERN, command_input):
            # Parse coordinate data
            raw_coords = command_input[1:command_input.index(')')].split(",")
            src = [int(x) for x in raw_coords]
            action = command_input[command_input.index(')') + 1]

            target = []
            if action == 'M':
                target_str = command_input.split("M")[1]
                target = [int(x) for x in target_str[1:target_str.index(')')].split(",")]

            # Boundary and logic checks
            if src[0] < 0 or src[0] >= sector.cols or src[1] < 0 or src[1] >= sector.rows or src[2] < 0 or src[
                2] >= sector.layers:
                log_file.write("Error: Command source coordinates out of bounds.\n")
                continue

            vessel = sector.matrix[src[2]][src[1]][src[0]]

            if not vessel:
                log_file.write(f"Error: Deep space coordinates ({src[0]},{src[1]},{src[2]}) are empty.\n")
                continue

            if vessel.fleet != fleet_id:
                log_file.write(f"Error: Unauthorized access to vessel at ({src[0]},{src[1]},{src[2]}).\n")
                continue

            beam_active = bool(re.match(CMD_FIRE, command_input))

            if action == 'M':
                if vessel.designation == "▲":
                    log_file.write(f"Error: Beam Emitters are locked to their sectors and cannot move.\n")
                elif target[0] < 0 or target[0] >= sector.cols or target[1] < 0 or target[1] >= sector.rows or target[
                    2] < 0 or target[2] >= sector.layers:
                    log_file.write("Error: Maneuver target out of spatial bounds.\n")
                elif abs(target[0] - src[0]) > 1 or abs(target[1] - src[1]) > 1 or abs(target[2] - src[2]) > 1:
                    log_file.write("Error: Thrusters limited to adjacent sectors only.\n")
                elif sector.matrix[target[2]][target[1]][
                    target[0]] is not None and vessel.designation != "╄" and src != target:
                    log_file.write("Error: Target sector is currently occupied by another vessel.\n")
                elif vessel.designation == "╄" and sector.matrix[target[2]][target[1]][target[0]] and \
                        sector.matrix[target[2]][target[1]][target[0]].designation not in phase_shifter_swaps:
                    log_file.write("Error: Phase Shift failed. Incompatible target vessel.\n")
                elif vessel.designation == "♚" and target[2] != (sector.layers - 1):
                    log_file.write("Error: Command Ship cannot descend from the flagship atmospheric layer.\n")
                else:
                    sector.relocate_vessel(src, target)
                    log_file.write(f"Fleet {active_fleet} executed trajectory maneuver {command_input}\n")
                    active_fleet = switch_fleet(active_fleet)
                    if not beam_active:
                        sector.export_sector_state(log_file)

            elif action in ["C", "A"]:
                vessel.rotate_vessel(action)
                log_file.write(f"Fleet {active_fleet} executed rotation maneuver {command_input}\n")
                active_fleet = switch_fleet(active_fleet)
                if not beam_active:
                    sector.export_sector_state(log_file)

            # Process Ion Beam Physics
            if beam_active:
                beam = sector.initialize_beam(fleet_id)
                while beam_active:
                    advance_beam_vector(beam)

                    if beam[0] < 0 or beam[0] >= sector.layers or beam[1] < 0 or beam[1] >= sector.rows or beam[
                        2] < 0 or beam[2] >= sector.cols:
                        beam_active = False
                        sector.export_sector_state(log_file)
                    elif sector.matrix[beam[0]][beam[1]][beam[2]] is None:
                        beam_active = True
                    else:
                        sector.matrix[beam[0]][beam[1]][beam[2]].process_beam_impact(beam)

                    if beam[3] == "Fleet Alpha Wins":
                        sector.export_sector_state(log_file)
                        log_file.write("Commander Alpha has decimated the enemy command ship. Alpha Victorious.\n")
                        return
                    elif beam[3] == "Fleet Beta Wins":
                        sector.export_sector_state(log_file)
                        log_file.write("Commander Beta has decimated the enemy command ship. Beta Victorious.\n")
                        return
                    elif beam[3] == "Absorbed":
                        sector.export_sector_state(log_file)
                        beam_active = False
                    elif beam[3] == "Hull_Breach":
                        sector.matrix[beam[0]][beam[1]][beam[2]] = None
                        sector.export_sector_state(log_file)
                        beam_active = False
        else:
            log_file.write("Command rejected: Unrecognized tactical pattern.\n")


def main():
    parser = argparse.ArgumentParser(description="Initialize 3D Space Fleet Tactical Simulator from config.")
    parser.add_argument("configFilePath", help="Path to the sector configuration file.")
    args = parser.parse_args()

    parent_folder = Path(__file__).parent
    save_folder = parent_folder.parent / "logs"
    save_folder.mkdir(parents=True, exist_ok=True)

    try:
        with open(args.configFilePath, encoding='utf-8') as f:
            save_path = save_folder / f"{Path(args.configFilePath).stem}_log.out"
            lines = f.readlines()

            # Read dimensions
            dims = lines[0].split(",")
            cols, rows, layers = int(dims[0]), int(dims[1]), int(dims[2])

            sector = SectorGrid(cols, rows, layers)

            # Parse grid from config
            for i in range(layers):
                for j in range(rows):
                    for k in range(cols):
                        char_data = lines[((3 + j) + (i * (rows + 2)))][1 + (k * 6)]
                        if char_data != ".":
                            fleet_id = lines[((3 + j) + (i * (rows + 2)))][3 + (k * 6)]
                            sector.deploy_vessel(i, j, k, char_data, fleet_id)

    except FileNotFoundError:
        save_path = save_folder / "missing_config.out"
        save_path.write_text(f"Error: Config file '{args.configFilePath}' not found in databanks.\n")
        return

    with open(save_path, "w", encoding="utf-8") as file:
        sector.export_sector_state(file)
        run_simulation(sector, file)


if __name__ == "__main__":
    main()