"""
Graphical User Interface for the Space Fleet Tactical Simulator.
Uses Tkinter to render a 3D matrix across multiple tabs and accepts text commands.
"""
import tkinter as tk
from tkinter import ttk, scrolledtext
from space_sector import SectorGrid


class SpaceFleetGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Space Fleet Tactical Command")
        self.root.geometry("700x800")
        self.root.configure(bg="#1e1e2e")  # Dark sci-fi background

        # --- GAME STATE INITIALIZATION ---
        self.cols, self.rows, self.layers = 8, 8, 3
        self.sector = SectorGrid(self.cols, self.rows, self.layers)
        self.active_fleet = 1
        self.setup_demo_board()

        # --- UI SETUP ---
        self.create_widgets()
        self.refresh_display()

    def setup_demo_board(self):
        """Deploys a few test vessels so the board isn't empty."""
        self.sector.deploy_vessel(0, 7, 3, "♚", "A")  # Alpha Command
        self.sector.deploy_vessel(0, 6, 3, "▲", "A")  # Alpha Emitter
        self.sector.deploy_vessel(0, 5, 3, "△", "A")  # Alpha Barrier

        self.sector.deploy_vessel(2, 0, 4, "♔", "B")  # Beta Command
        self.sector.deploy_vessel(2, 1, 4, "▼", "B")  # Beta Emitter
        self.sector.deploy_vessel(1, 3, 3, "⬆", "B")  # Relay on middle layer

    def create_widgets(self):
        """Builds the Tkinter UI layout."""
        # 1. Title Label
        title = tk.Label(self.root, text="TACTICAL SECTOR GRID", font=("Courier", 20, "bold"), bg="#1e1e2e",
                         fg="#a6accd")
        title.pack(pady=10)

        # 2. Tabs for 3D Layers (Z-Axis)
        style = ttk.Style()
        style.theme_use('default')
        style.configure('TNotebook', background="#1e1e2e", borderwidth=0)
        style.configure('TNotebook.Tab', font=("Courier", 12), padding=[10, 5])

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=True, fill='both', padx=20, pady=10)

        self.layer_frames = []
        self.grid_labels = [[[None for _ in range(self.cols)] for _ in range(self.rows)] for _ in range(self.layers)]

        # Generate a grid of labels for each layer
        for z in range(self.layers):
            frame = tk.Frame(self.notebook, bg="#181825")
            self.notebook.add(frame, text=f"Spatial Layer {z}")
            self.layer_frames.append(frame)

            for y in range(self.rows):
                for x in range(self.cols):
                    lbl = tk.Label(frame, text=".", font=("Courier", 24), bg="#181825", fg="#45475a", width=3, height=1,
                                   relief="ridge")
                    lbl.grid(row=y, column=x, padx=2, pady=2)
                    self.grid_labels[z][y][x] = lbl

        # 3. Command Input Area
        cmd_frame = tk.Frame(self.root, bg="#1e1e2e")
        cmd_frame.pack(fill="x", padx=20, pady=10)

        tk.Label(cmd_frame, text="Enter Command:", font=("Courier", 12), bg="#1e1e2e", fg="#a6accd").pack(side="left")

        self.cmd_entry = tk.Entry(cmd_frame, font=("Courier", 14), width=30, bg="#313244", fg="#cdd6f4",
                                  insertbackground="white")
        self.cmd_entry.pack(side="left", padx=10)
        self.cmd_entry.bind("<Return>", self.process_gui_command)  # Pressing Enter runs the command

        fire_btn = tk.Button(cmd_frame, text="EXECUTE", font=("Courier", 12, "bold"), bg="#89b4fa", fg="#11111b",
                             command=lambda: self.process_gui_command(None))
        fire_btn.pack(side="left")

        # 4. Operations Log
        self.log_box = scrolledtext.ScrolledText(self.root, height=8, font=("Courier", 10), bg="#11111b", fg="#a6e3a1")
        self.log_box.pack(fill="x", padx=20, pady=10)
        self.log("System Online. Awaiting Fleet Alpha command...")

    def refresh_display(self):
        """Updates the visual grid based on the backend matrix."""
        for z in range(self.layers):
            for y in range(self.rows):
                for x in range(self.cols):
                    vessel = self.sector.matrix[z][y][x]
                    lbl = self.grid_labels[z][y][x]
                    if vessel:
                        # Fleet A is Cyan, Fleet B is Red
                        color = "#89dceb" if vessel.fleet == "A" else "#f38ba8"
                        lbl.config(text=vessel.designation, fg=color)
                    else:
                        lbl.config(text=".", fg="#45475a")

    def log(self, message: str):
        """Prints text to the operations log window."""
        self.log_box.insert(tk.END, message + "\n")
        self.log_box.see(tk.END)  # Auto-scroll to bottom

    def process_gui_command(self, event):
        """Bridges the user input to the game logic."""
        command = self.cmd_entry.get().strip()
        if not command:
            return

        self.cmd_entry.delete(0, tk.END)
        self.log(f"> {command}")

        # NOTE: For a full implementation, you would copy the regex checking and
        # movement logic from 'run_simulation' in fleet_simulator.py right here!
        # For this UI demo, we will just simulate a basic response:

        if command.upper() == "Q":
            self.root.quit()
        else:
            self.log(f"Command '{command}' registered. (Backend validation pending...)")
            self.refresh_display()


if __name__ == "__main__":
    root = tk.Tk()
    app = SpaceFleetGUI(root)
    root.mainloop()