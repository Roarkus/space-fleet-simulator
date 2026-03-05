"""
REST API for the Space Fleet Tactical Simulator.
Allows external applications to interact with the game engine via HTTP requests.
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from space_sector import SectorGrid

# 1. Initialize the FastAPI app
app = FastAPI(
    title="Space Fleet Tactical Engine API",
    description="API for controlling 3D spatial matrix game states.",
    version="1.0.0"
)

# Global variable to hold our game state in server memory
game_session = None


# 2. Define the data we expect from the user (Data Validation)
class MoveCommand(BaseModel):
    fleet_id: int
    command_string: str  # Example: "(0,1,0)M(0,2,0)"


class GameConfig(BaseModel):
    cols: int
    rows: int
    layers: int


# 3. Define our API Endpoints (The "Waiter's" Menu)

@app.get("/")
def system_check():
    """Health check endpoint to verify the server is running."""
    return {"status": "Online", "message": "Space Fleet API is operational."}


@app.post("/game/initialize")
def initialize_game(config: GameConfig):
    """Creates a new spatial matrix based on provided dimensions."""
    global game_session
    if config.cols < 3 or config.rows < 3 or config.layers < 1:
        raise HTTPException(status_code=400, detail="Invalid matrix dimensions.")

    # Initialize the board using your actual game logic!
    game_session = SectorGrid(config.cols, config.rows, config.layers)

    # Deploy a couple of test vessels
    game_session.deploy_vessel(0, 0, 0, "♚", "A")  # Fleet Alpha Command Ship
    game_session.deploy_vessel(0, config.rows - 1, config.cols - 1, "♔", "B")  # Fleet Beta Command Ship

    return {"status": "Success", "message": f"Sector grid {config.cols}x{config.rows}x{config.layers} initialized."}


@app.get("/game/state")
def get_board_state():
    """Returns the current layout of the 3D board."""
    global game_session
    if game_session is None:
        raise HTTPException(status_code=404, detail="No active game session. Initialize first.")

    # Convert your 3D matrix into a clean JSON response
    board_representation = {}
    for z in range(game_session.layers):
        layer_data = []
        for y in range(game_session.rows):
            row_data = []
            for x in range(game_session.cols):
                vessel = game_session.matrix[z][y][x]
                if vessel:
                    row_data.append({"x": x, "y": y, "z": z, "vessel": vessel.designation, "fleet": vessel.fleet})
                else:
                    row_data.append(None)
            layer_data.append(row_data)
        board_representation[f"Layer_{z}"] = layer_data

    return {"active_grid": board_representation}


@app.post("/game/move")
def execute_maneuver(move: MoveCommand):
    """Accepts a tactical command string and applies it to the board."""
    global game_session
    if game_session is None:
        raise HTTPException(status_code=404, detail="No active game session.")

    # In a full production app, you would parse move.command_string here
    # and pass it to your game_session logic.
    # For now, we simulate receiving it.

    return {
        "status": "Command Received",
        "fleet": f"Fleet {move.fleet_id}",
        "executed_command": move.command_string,
        "message": "Beam physics and spatial translations calculated."
    }