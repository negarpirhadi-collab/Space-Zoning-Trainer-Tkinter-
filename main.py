"""
Spatial Layout Studio
A simple Tkinter application for arranging architectural spaces and
visualizing their spatial relationships.
"""

import math
import tkinter as tk
from tkinter import messagebox


# ---------------------------------------------------------------------------
# Application settings
# ---------------------------------------------------------------------------

WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 850

SPACE_WIDTH = 140
SPACE_HEIGHT = 70

BACKGROUND_COLOR = "#FFFFFF"
TOOLBAR_COLOR = "#ECEFF1"
CONNECTION_COLOR = "#263238"


# ---------------------------------------------------------------------------
# Space categories and appearance
# ---------------------------------------------------------------------------

SPACE_ZONES = {
    "Entrance": "public",
    "Living Room": "public",
    "Kitchen": "public",
    "Circulation Space": "semi_private",
    "Bedroom": "private",
    "Bathroom": "private",
    "Toilet": "private",
}

SPACE_COLORS = {
    "Entrance": "#5C6BC0",
    "Living Room": "#42A5F5",
    "Kitchen": "#26A69A",
    "Circulation Space": "#7E57C2",
    "Bedroom": "#EC407A",
    "Bathroom": "#FF7043",
    "Toilet": "#8D6E63",
}

ZONE_COLORS = {
    "public": "#EEF3F8",
    "semi_private": "#E8EEF5",
    "private": "#F2ECF2",
}

ZONE_TITLES = {
    "public": "PUBLIC",
    "semi_private": "SEMI-PRIVATE",
    "private": "PRIVATE",
}


# ---------------------------------------------------------------------------
# Space item
# ---------------------------------------------------------------------------

class Space:
    """A draggable space block displayed on the application canvas."""

    def __init__(self, app, name, x, y):
        self.app = app
        self.name = name
        self.x = x
        self.y = y
        self.width = SPACE_WIDTH
        self.height = SPACE_HEIGHT
        self.color = SPACE_COLORS[name]

        self.shadow = self.app.canvas.create_rectangle(
            x + 3,
            y + 3,
            x + self.width + 3,
            y + self.height + 3,
            fill="#D0D7DE",
            outline="",
            tags=("space_item",),
        )

        self.rectangle = self.app.canvas.create_rectangle(
            x,
            y,
            x + self.width,
            y + self.height,
            fill=self.color,
            outline="white",
            width=2,
            tags=("space_item",),
        )

        self.label = self.app.canvas.create_text(
            x + self.width / 2,
            y + self.height / 2,
            text=self.name,
            fill="white",
            font=("Arial", 11, "bold"),
            tags=("space_item",),
        )

        for item in (self.rectangle, self.label):
            self.app.canvas.tag_bind(item, "<Button-1>", self.on_click)
            self.app.canvas.tag_bind(item, "<B1-Motion>", self.on_drag)

    def center(self):
        """Return the center coordinates of the space block."""
        return (
            self.x + self.width / 2,
            self.y + self.height / 2,
        )

    def edge_point_towards(self, target_x, target_y):
        """Return the point on the block's edge facing a target point."""
        center_x, center_y = self.center()

        dx = target_x - center_x
        dy = target_y - center_y
        angle = math.atan2(dy, dx)

        return (
            center_x + (self.width / 2) * math.cos(angle),
            center_y + (self.height / 2) * math.sin(angle),
        )

    def on_click(self, _event):
        """Select this space when connection mode is active."""
        if self.app.connection_mode:
            self.app.connect_spaces(self)

    def on_drag(self, event):
        """Move the space block and update its connected lines."""
        self.x = event.x
        self.y = event.y

        self.app.canvas.coords(
            self.shadow,
            self.x + 3,
            self.y + 3,
            self.x + self.width + 3,
            self.y + self.height + 3,
        )

        self.app.canvas.coords(
            self.rectangle,
            self.x,
            self.y,
            self.x + self.width,
            self.y + self.height,
        )

        self.app.canvas.coords(
            self.label,
            self.x + self.width / 2,
            self.y + self.height / 2,
        )

        self.app.update_connections()


# ---------------------------------------------------------------------------
# Main application
# ---------------------------------------------------------------------------

class SpatialLayoutStudio:
    """Main application window and spatial-layout editor."""

    def __init__(self, root):
        self.root = root
        self.root.title("Spatial Layout Studio")
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.minsize(900, 600)

        self.spaces = []
        self.connections = []
        self.connection_mode = False
        self.selected_space = None
        self._resize_job = None

        self._create_canvas()
        self._create_toolbar()
        self._create_space_palette()

    # -----------------------------------------------------------------------
    # Interface setup
    # -----------------------------------------------------------------------

    def _create_canvas(self):
        self.canvas = tk.Canvas(
            self.root,
            bg=BACKGROUND_COLOR,
            highlightthickness=0,
        )
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self._on_canvas_resize)

    def _create_toolbar(self):
        toolbar = tk.Frame(self.root, bg=TOOLBAR_COLOR)
        toolbar.place(x=0, y=0, relwidth=1, height=60)

        instruction = (
            "Arrange the spaces according to their public and private "
            "categories, then define the connections between them."
        )

        tk.Label(
            toolbar,
            text=instruction,
            bg=TOOLBAR_COLOR,
            font=("Arial", 10, "bold"),
            anchor="w",
        ).pack(side="left", padx=12, fill="y")

        self.connection_button = tk.Button(
            toolbar,
            text="Connections",
            command=self.toggle_connection_mode,
            bg="#455A64",
            fg="white",
            activebackground="#37474F",
            activeforeground="white",
            relief="flat",
            padx=10,
        )
        self.connection_button.pack(side="right", padx=5, pady=12)

        tk.Button(
            toolbar,
            text="Check Layout",
            command=self.check_layout,
            bg="#546E7A",
            fg="white",
            activebackground="#455A64",
            activeforeground="white",
            relief="flat",
            padx=10,
        ).pack(side="right", padx=5, pady=12)

        tk.Button(
            toolbar,
            text="Clear",
            command=self.clear_layout,
            bg="#78909C",
            fg="white",
            activebackground="#607D8B",
            activeforeground="white",
            relief="flat",
            padx=10,
        ).pack(side="right", padx=5, pady=12)

    def _create_space_palette(self):
        palette = tk.Frame(self.root, bg=TOOLBAR_COLOR)
        palette.place(x=10, y=70)

        tk.Label(
            palette,
            text="ADD SPACE",
            bg=TOOLBAR_COLOR,
            fg="#37474F",
            font=("Arial", 9, "bold"),
        ).pack(pady=(5, 8))

        for space_name, color in SPACE_COLORS.items():
            tk.Button(
                palette,
                text=space_name,
                command=lambda name=space_name: self.add_space(name),
                bg=color,
                fg="white",
                activebackground=color,
                activeforeground="white",
                width=17,
                relief="flat",
            ).pack(pady=2, padx=5)

    # -----------------------------------------------------------------------
    # Canvas and zone management
    # -----------------------------------------------------------------------

    def _on_canvas_resize(self, _event):
        """Debounce canvas redraws while the window is being resized."""
        if self._resize_job is not None:
            self.canvas.after_cancel(self._resize_job)

        self._resize_job = self.canvas.after(30, self._redraw_canvas)

    def _redraw_canvas(self):
        self._resize_job = None
        self.draw_zones()
        self.update_connections()

    def draw_zones(self):
        """Draw the public, semi-private, and private background zones."""
        self.canvas.delete("background")

        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()

        if canvas_width < 100:
            canvas_width = WINDOW_WIDTH
        if canvas_height < 100:
            canvas_height = WINDOW_HEIGHT

        zone_width = canvas_width / 3
        zone_order = ("public", "semi_private", "private")

        for index, zone_name in enumerate(zone_order):
            x_start = index * zone_width
            x_end = (index + 1) * zone_width

            self.canvas.create_rectangle(
                x_start,
                0,
                x_end,
                canvas_height,
                fill=ZONE_COLORS[zone_name],
                outline="",
                tags=("background",),
            )

            self.canvas.create_text(
                (x_start + x_end) / 2,
                30,
                text=ZONE_TITLES[zone_name],
                font=("Arial", 14, "bold"),
                fill="#455A64",
                tags=("background",),
            )

        # Keep background zones behind all spaces and connection lines.
        self.canvas.tag_lower("background")

    # -----------------------------------------------------------------------
    # Space management
    # -----------------------------------------------------------------------

    def add_space(self, name):
        """Add a new space block to the canvas."""
        offset = len(self.spaces) * 20

        space = Space(
            self,
            name,
            200 + offset,
            150 + offset,
        )
        self.spaces.append(space)

    def clear_layout(self):
        """Remove all spaces and connections from the canvas."""
        self.canvas.delete("all")
        self.spaces.clear()
        self.connections.clear()
        self.selected_space = None
        self.draw_zones()

    # -----------------------------------------------------------------------
    # Connection management
    # -----------------------------------------------------------------------

    def toggle_connection_mode(self):
        """Enable or disable the mode used to connect two spaces."""
        self.connection_mode = not self.connection_mode
        self.selected_space = None

        if self.connection_mode:
            self.connection_button.config(
                text="Connection Mode: ON",
                bg="#263238",
            )
        else:
            self.connection_button.config(
                text="Connections",
                bg="#455A64",
            )

    def connect_spaces(self, space):
        """Create a connection between two selected spaces."""
        if self.selected_space is None:
            self.selected_space = space
            return

        first_space = self.selected_space
        second_space = space

        if first_space is second_space:
            self.selected_space = None
            return

        # Prevent duplicate connections.
        connection_exists = any(
            (
                connection["space_a"] is first_space
                and connection["space_b"] is second_space
            )
            or (
                connection["space_a"] is second_space
                and connection["space_b"] is first_space
            )
            for connection in self.connections
        )

        if connection_exists:
            self.selected_space = None
            return

        line = self.canvas.create_line(
            0,
            0,
            0,
            0,
            width=3,
            fill=CONNECTION_COLOR,
        )

        self.connections.append(
            {
                "space_a": first_space,
                "space_b": second_space,
                "line": line,
            }
        )

        self.selected_space = None
        self.update_connections()

    def update_connections(self):
        """Reposition all connection lines after spaces move or the canvas resizes."""
        for connection in self.connections:
            space_a = connection["space_a"]
            space_b = connection["space_b"]

            center_a = space_a.center()
            center_b = space_b.center()

            point_a = space_a.edge_point_towards(*center_b)
            point_b = space_b.edge_point_towards(*center_a)

            self.canvas.coords(
                connection["line"],
                *point_a,
                *point_b,
            )

            # Keep connection lines behind the space blocks.
            self.canvas.tag_lower(connection["line"], "space_item")

    # -----------------------------------------------------------------------
    # Layout evaluation
    # -----------------------------------------------------------------------

    def _get_zone_from_position(self, space):
        """Determine the zone containing the center of a space block."""
        canvas_width = self.canvas.winfo_width()
        zone_width = canvas_width / 3
        center_x, _ = space.center()

        if center_x < zone_width:
            return "public"
        if center_x < 2 * zone_width:
            return "semi_private"
        return "private"

    def check_layout(self):
        """Evaluate space placement and the connections between spaces."""
        errors = []
        score = 100

        # Check whether each space is placed in its designated zone.
        for space in self.spaces:
            expected_zone = SPACE_ZONES[space.name]
            actual_zone = self._get_zone_from_position(space)

            if actual_zone != expected_zone:
                score -= 10
                errors.append(
                    f"{space.name} is not placed in its designated zone."
                )

        # Check spatial relationships represented by the connection lines.
        has_circulation_space = any(
            space.name == "Circulation Space"
            for space in self.spaces
        )

        for connection in self.connections:
            space_a = connection["space_a"]
            space_b = connection["space_b"]

            zone_a = SPACE_ZONES[space_a.name]
            zone_b = SPACE_ZONES[space_b.name]

            if (
                zone_a == "public"
                and zone_b == "public"
                and not has_circulation_space
            ):
                score -= 10
                errors.append(
                    "A connection between public spaces should pass "
                    "through a circulation space."
                )

            if (
                (zone_a == "public" and zone_b == "private")
                or (zone_a == "private" and zone_b == "public")
            ):
                score -= 20
                errors.append(
                    f"A direct connection between {space_a.name} and "
                    f"{space_b.name} is not allowed."
                )

        score = max(0, score)

        if errors:
            messagebox.showwarning(
                "Layout Evaluation",
                f"Score: {score}/100\n\n" + "\n".join(errors),
            )
        else:
            messagebox.showinfo(
                "Layout Evaluation",
                f"Score: {score}/100\n\nThe layout is valid!",
            )


# ---------------------------------------------------------------------------
# Application entry point
# ---------------------------------------------------------------------------

def main():
    root = tk.Tk()
    SpatialLayoutStudio(root)
    root.mainloop()


if __name__ == "__main__":
    main()
