from pathlib import Path
from tkinter import messagebox

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from PIL import Image


ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg"}


def available_image_names():
    return sorted(
        path.name
        for path in ASSETS_DIR.iterdir()
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    )


def default_image_name(title):
    image_stem = title.lower().replace(" ", "_").replace(":", "").replace("'", "")
    return next(
        (name for name in available_image_names() if Path(name).stem.lower() == image_stem),
        None,
    )


class GameChartsWindow(ctk.CTkToplevel):
    CHARTS = {
        "Număr de jocuri pe categorie": "count",
        "Ore medii pe categorie": "hours",
        "Spațiu mediu pe categorie": "storage",
    }
    CATEGORY_NAMES = {
        "ActionAdventure": "Action-Adventure",
        "OpenWorldRPG": "Open World RPG",
        "SoulsLike": "Soulslike",
    }

    def __init__(self, master, games):
        super().__init__(master)
        self.title("Statistici jocuri")
        self.geometry("850x560")
        self.minsize(620, 420)
        self.games = games

        self.chart_option = ctk.CTkOptionMenu(
            self,
            values=list(self.CHARTS),
            command=self.update_chart,
        )
        self.chart_option.pack(anchor="e", padx=16, pady=(16, 0))

        self.figure = Figure(figsize=(8, 4.5), dpi=100, tight_layout=True)
        self.axes = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=12, pady=12)
        self.update_chart(self.chart_option.get())

    def update_chart(self, selection):
        chart_type = self.CHARTS[selection]
        categories = {
            name: [game for game in self.games if type(game).__name__ == game_type]
            for game_type, name in self.CATEGORY_NAMES.items()
        }
        labels = list(categories)

        if chart_type == "count":
            values = [len(categories[label]) for label in labels]
            axis_label = "Număr de jocuri"
        elif chart_type == "hours":
            values = [
                sum(game.get_hours() for game in categories[label])
                / len(categories[label])
                if categories[label]
                else 0
                for label in labels
            ]
            axis_label = "Ore, în medie"
        else:
            values = [
                sum(game.get_storage_gb() for game in categories[label])
                / len(categories[label])
                if categories[label]
                else 0
                for label in labels
            ]
            axis_label = "GB, în medie"

        self.axes.clear()
        self.axes.bar(labels, values, color=["#36a269", "#e5a944", "#518acb"])
        self.axes.set_title(selection)
        self.axes.set_ylabel(axis_label)
        self.axes.tick_params(axis="x", labelrotation=8)
        self.canvas.draw()


class GameItemFrame(ctk.CTkFrame):
    def __init__(
        self, master, game_data, on_edit_callback=None, on_delete_callback=None, **kwargs
    ):
        super().__init__(master, **kwargs)
        self.game_data = game_data
        self.on_edit_callback = on_edit_callback
        self.on_delete_callback = on_delete_callback
        self.configure(
            fg_color="#2b2b2b",
            corner_radius=10,
            border_width=1,
            border_color="#444",
        )

        title = game_data.title
        image_name = getattr(game_data, "image_name", None)
        if image_name is None:
            image_name = default_image_name(title)
        image_path = ASSETS_DIR / image_name if image_name else None
        if image_path and image_path.is_file() and image_path.parent == ASSETS_DIR:
            with Image.open(image_path) as source_image:
                self.ctk_image = ctk.CTkImage(
                    light_image=source_image.copy(),
                    dark_image=source_image.copy(),
                    size=(80, 60),
                )
            ctk.CTkLabel(self, image=self.ctk_image, text="").pack(
                side="left", padx=10, pady=8
            )

        details = ctk.CTkFrame(self, fg_color="transparent")
        details.pack(side="left", fill="both", expand=True, padx=10, pady=8)
        ctk.CTkLabel(
            details,
            text=title,
            font=("Arial", 16, "bold"),
            text_color="white",
            anchor="w",
        ).pack(anchor="w")
        detail_text = (
            f"{game_data.genre}  |  {game_data.get_hours()} hours  |  "
            f"{game_data.get_storage_gb()} GB  |  {game_data.difficulty}\n"
            f"GPU: {game_data.get_power_needed()}  |  {game_data.goty_awards}  |  "
            f"{game_data.age_restriction}  |  {game_data.reviews}"
        )
        ctk.CTkLabel(
            details, text=detail_text, anchor="w", justify="left", wraplength=430
        ).pack(anchor="w", pady=(4, 0))

        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(side="right", padx=12, pady=8)
        ctk.CTkButton(
            actions,
            text="Editează",
            width=80,
            command=self.edit_item,
        ).pack(pady=(0, 6))
        ctk.CTkButton(
            actions,
            text="Șterge",
            fg_color="#a83232",
            hover_color="#822525",
            width=80,
            corner_radius=8,
            command=self.delete_item,
        ).pack()

    def edit_item(self):
        if self.on_edit_callback:
            self.on_edit_callback(self.game_data)

    def delete_item(self):
        if self.on_delete_callback:
            self.on_delete_callback(self.game_data)


class AddGameWindow(ctk.CTkToplevel):
    def __init__(self, master, on_submit_callback, game=None):
        super().__init__(master)
        self.game = game
        self.title("Editează joc" if game else "Adaugă joc nou")
        self.geometry("460x680")
        self.minsize(420, 560)
        self.on_submit_callback = on_submit_callback
        self.transient(master)
        self.grab_set()

        form_title = "Editează detaliile jocului" if game else "Detalii joc nou"
        ctk.CTkLabel(self, text=form_title, font=("Arial", 18, "bold")).pack(
            pady=(15, 5)
        )

        self.form = ctk.CTkScrollableFrame(self, label_text="Caracteristici")
        self.form.pack(fill="both", expand=True, padx=15, pady=10)
        self.entries = {}

        self.add_entry("title", "Nume joc")
        self.add_option(
            "category",
            "Tipul jocului",
            ["Action-Adventure", "Open World RPG", "Soulslike"],
        )
        self.add_entry("genre", "Gen (ex. Action RPG)")
        self.add_entry("hours", "Durata estimată (ore)")
        self.add_entry("storage_gb", "Spațiu necesar (GB)")
        self.add_option(
            "difficulty", "Dificultate", ["Casual", "Moderat", "Hard", "Hardcore"]
        )
        self.add_entry("power_needed", "Placă video recomandată")
        self.add_entry("goty_awards", "Premii")
        self.add_option(
            "age_restriction",
            "Restricție de vârstă",
            ["Everyone", "Teen (13+)", "Mature (18+)"],
        )
        self.add_option(
            "reviews",
            "Recenzii",
            ["Overwhelmingly Positive", "Very Positive", "Positive", "Mixed"],
        )
        self.image_options = ["Fără imagine", *available_image_names()]
        self.add_option("image_name", "Imagine din assets", self.image_options)
        if game:
            self.populate_game_data(game)

        self.error_label = ctk.CTkLabel(self, text="", text_color="#ff6b6b")
        self.error_label.pack(pady=(0, 4))
        ctk.CTkButton(
            self,
            text="Salvează modificările" if game else "Salvează jocul",
            fg_color="#2b8232",
            hover_color="#1f6125",
            command=self.submit_data,
        ).pack(pady=(0, 15))

    def add_entry(self, key, label):
        ctk.CTkLabel(self.form, text=label).pack(anchor="w", padx=10, pady=(8, 0))
        entry = ctk.CTkEntry(self.form)
        entry.pack(fill="x", padx=10, pady=(3, 0))
        self.entries[key] = entry

    def add_option(self, key, label, values):
        ctk.CTkLabel(self.form, text=label).pack(anchor="w", padx=10, pady=(8, 0))
        option = ctk.CTkOptionMenu(self.form, values=values)
        option.pack(fill="x", padx=10, pady=(3, 0))
        self.entries[key] = option

    def populate_game_data(self, game):
        category_by_type = {
            "ActionAdventure": "Action-Adventure",
            "OpenWorldRPG": "Open World RPG",
            "SoulsLike": "Soulslike",
        }
        image_name = getattr(game, "image_name", None)
        if image_name is None:
            image_name = default_image_name(game.title)
        if image_name not in self.image_options:
            image_name = "Fără imagine"

        values = {
            "title": game.title,
            "category": category_by_type[type(game).__name__],
            "genre": game.genre,
            "hours": game.get_hours(),
            "storage_gb": game.get_storage_gb(),
            "difficulty": game.difficulty,
            "power_needed": game.get_power_needed(),
            "goty_awards": game.goty_awards,
            "age_restriction": game.age_restriction,
            "reviews": game.reviews,
            "image_name": image_name or "Fără imagine",
        }
        for key, value in values.items():
            widget = self.entries[key]
            if isinstance(widget, ctk.CTkOptionMenu):
                widget.set(str(value))
            else:
                widget.insert(0, str(value))

    def submit_data(self):
        data = {
            key: widget.get().strip()
            for key, widget in self.entries.items()
        }
        if any(not value for value in data.values()):
            self.error_label.configure(text="Completează toate câmpurile.")
            return

        if data["image_name"] == "Fără imagine":
            data["image_name"] = ""

        try:
            data["hours"] = int(data["hours"])
            data["storage_gb"] = int(data["storage_gb"])
            data["power_needed"] = int(data["power_needed"])
        except ValueError:
            self.error_label.configure(
                text="Orele, spațiul și placa video trebuie să fie numere întregi."
            )
            return

        if any(data[key] < 0 for key in ("hours", "storage_gb", "power_needed")):
            self.error_label.configure(text="Valorile numerice nu pot fi negative.")
            return

        self.on_submit_callback(data)
        self.destroy()


class GameView(ctk.CTk):
    def __init__(self, games_list, on_add_callback=None, on_delete_callback=None):
        super().__init__()
        self.title("Lista jocurilor")
        self.geometry("850x720")
        self.minsize(650, 500)

        self.games_list = games_list
        self.on_add_callback = on_add_callback
        self.on_delete_callback = on_delete_callback
        self.on_edit_callback = None
        self.on_sort_callback = None

        self.header_label = ctk.CTkLabel(
            self, text="Lista jocurilor", font=("Arial", 20, "bold")
        )
        self.header_label.pack(pady=(12, 5))

        controls = ctk.CTkFrame(self, fg_color="transparent")
        controls.pack(fill="x", padx=15, pady=5)
        ctk.CTkButton(
            controls,
            text="+ Adaugă joc",
            fg_color="#2b8232",
            hover_color="#1f6125",
            command=self.open_add_window,
        ).pack(side="left")
        ctk.CTkButton(
            controls,
            text="Grafice",
            command=self.open_charts,
        ).pack(side="left", padx=(8, 0))

        self.sort_option = ctk.CTkOptionMenu(
            controls,
            values=["Nume", "Ore de joc", "Spațiu (GB)"],
        )
        self.sort_option.pack(side="right", padx=(8, 0))
        ctk.CTkButton(
            controls,
            text="Sortează",
            command=self.sort_games,
        ).pack(side="right")

        self.scrollable_frame = ctk.CTkScrollableFrame(self, label_text="Jocuri")
        self.scrollable_frame.pack(
            pady=10, padx=15, fill="both", expand=True
        )
        self.render_games()

    def set_callbacks(
        self, on_add_callback, on_edit_callback, on_delete_callback, on_sort_callback
    ):
        self.on_add_callback = on_add_callback
        self.on_edit_callback = on_edit_callback
        self.on_delete_callback = on_delete_callback
        self.on_sort_callback = on_sort_callback

    def render_games(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        for game in self.games_list:
            frame = GameItemFrame(
                self.scrollable_frame,
                game_data=game,
                on_edit_callback=self.open_edit_window,
                on_delete_callback=self.handle_delete,
            )
            frame.pack(fill="x", pady=5, padx=5)

    def handle_delete(self, game):
        if self.on_delete_callback:
            self.on_delete_callback(game)

    def open_add_window(self):
        AddGameWindow(self, on_submit_callback=self.handle_add_game)

    def open_charts(self):
        GameChartsWindow(self, self.games_list)

    def open_edit_window(self, game):
        AddGameWindow(
            self,
            on_submit_callback=lambda game_data: self.handle_edit_game(
                game, game_data
            ),
            game=game,
        )

    def handle_add_game(self, game_data):
        if self.on_add_callback:
            self.on_add_callback(game_data)

    def handle_edit_game(self, game, game_data):
        if self.on_edit_callback:
            self.on_edit_callback(game, game_data)

    def sort_games(self):
        if self.on_sort_callback:
            sort_key = {
                "Nume": "name",
                "Ore de joc": "hours",
                "Spațiu (GB)": "gb",
            }[self.sort_option.get()]
            self.on_sort_callback(sort_key)

    def display_data(self, title, games_list):
        self.header_label.configure(text=title)
        self.games_list = games_list
        self.render_games()

    def show_error(self, message):
        messagebox.showerror("Eroare", message, parent=self)
