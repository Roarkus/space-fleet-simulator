# 🚀 3D Space Fleet Tactical Simulator

![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue)
![Architecture](https://img.shields.io/badge/Architecture-OOP%20%7C%20MVC-success)
![Frameworks](https://img.shields.io/badge/Frameworks-FastAPI%20%7C%20Tkinter-lightgrey)

A highly modular, turn-based tactical simulation engine built entirely in Python. This project demonstrates advanced spatial coordinate processing, rigid Object-Oriented Programming (OOP) principles, and robust File I/O operations. 

Originally built as a command-line engine, the core physics and game state logic have been completely decoupled, allowing the system to run simultaneously as a **CLI application**, an **Event-Driven Desktop GUI**, and a **RESTful API**.

## 🧠 Core Technical Concepts Demonstrated

* **3D Matrix Math (Z-Axis Layers):** The game board is built on a multi-dimensional array `[Z][Y][X]`, allowing vessels to maneuver not just cardinally, but spatially across different vertical layers.
* **Object-Oriented Architecture (OOP):** Deep utilization of inheritance and polymorphism. All vessels inherit from a base `Spacecraft` class, overriding methods like `process_beam_impact()` to handle complex, specialized physics (e.g., ray deflections, phase shifting, and spatial warping).
* **File I/O & State Management:** Complex game states are loaded from `.txt` configuration files via regex parsing and custom string interpolation, while battle logs and board states are dynamically written to output files.
* **Decoupled Logic:** The core mathematical engine (`space_sector.py`) operates independently of the interfaces, enabling seamless integration with Tkinter and FastAPI.

---

## 💻 Technologies Used

* **Language:** Python 3.10+
* **Backend Framework:** FastAPI, Uvicorn (For RESTful API endpoints)
* **Data Validation:** Pydantic
* **Frontend UI:** Tkinter (Built-in Python Event-Driven GUI)
* **Standard Libraries:** `typing`, `re` (Regex), `argparse`, `pathlib`

---

## ⚙️ Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/YourUsername/space-fleet-simulator.git
   cd space-fleet-simulator
2. **Create a virtual environment (Optional but recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
3. **Install API Dependencies:**
   *(Only required if running the FastAPI server)
   ```bash
   pip install fastapi uvicorn pydantic
   
## 🎮 How to Run
Because of the decoupled architecture, you can interface with the simulation engine in three different ways:
1. Command Line Interface (CLI Engine)
Run the core engine through the terminal. This mode reads a spatial configuration file and writes real-time logs to an output directory.
code
Bash
python fleet_simulator.py config_1.txt
2. Graphical Desktop UI (Tkinter)
Launch the event-driven Desktop GUI to view the 3D matrix split across Z-layer tabs, featuring live updates and a command input terminal.
code
Bash
python gui.py
3. RESTful API Server (FastAPI)
Launch the backend as a stateless web service to allow external applications to interact with the matrix via HTTP requests.
code
Bash
uvicorn api:app --reload
Once the server is running, navigate to http://127.0.0.1:8000/docs in your browser to view the interactive Swagger UI and test the endpoints.
