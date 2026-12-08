import sys
from pathlib import Path
from tkinter import messagebox

import customtkinter as ctk
from dotenv import load_dotenv

from model.game_model import GameModel  # În loc de models.game_model
from model.game_repository import PostgresGameRepository
from presenter.game_presenter import GamePresenter  # sau presenter.game_presenter
from model.video_games.ActionAdventure import ActionAdventure
from model.video_games.OpenWorld import OpenWorldRPG
from model.video_games.SoulsLike import SoulsLike
from views.game_view import GameView


ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("green")

APP_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
ENV_FILE = APP_DIR / ".env"
if getattr(sys, "frozen", False) and not ENV_FILE.exists():
    ENV_FILE = APP_DIR.parent / ".env"
load_dotenv(ENV_FILE)


if __name__ == "__main__":
    # Toate cele 30 de obiecte combinate într-o singură listă (valori orientative actualizate)
    all_games = [
        # Open World RPG
        OpenWorldRPG("The Witcher 3", "Action RPG", 105, 50, "Moderat", 5060, "GOTY Winner (250+ Awards)", "Mature (18+)", "Overwhelmingly Positive"),
        OpenWorldRPG("Monster Hunter World", "Co-op RPG", 110, 95, "Moderat", 5060, "Nominated", "Teen (13+)", "Very Positive"),
        OpenWorldRPG("Monster Hunter Wilds", "Action RPG", 65, 75, "Moderat", 5070, "Nominated", "Teen (13+)", "Mixed"),
        OpenWorldRPG("Horizon Zero Dawn", "Open World", 35, 100, "Moderat", 5060, "Nominated", "Teen (13+)", "Very Positive"),
        OpenWorldRPG("Red Dead Redemption 2", "Open World", 80, 120, "Moderat", 5060, "175+ Awards", "Mature (18+)", "Overwhelmingly Positive"),
        OpenWorldRPG("Cyberpunk 2077", "Action RPG", 60, 70, "Moderat", 5070, "Best Ongoing / Awards", "Mature (18+)", "Very Positive"),
        OpenWorldRPG("Skyrim", "Open World", 90, 15, "Casual", 5050, "GOTY Winner (200+ Awards)", "Mature (18+)", "Very Positive"),
        OpenWorldRPG("Fallout 4", "Open World", 80, 35, "Moderat", 5050, "GOTY Winner", "Mature (18+)", "Very Positive"),
        OpenWorldRPG("Dragon Age: Inquisition", "Action RPG", 75, 55, "Moderat", 5050, "GOTY Winner", "Mature (18+)", "Mostly Positive"),
        OpenWorldRPG("Assassin's Creed Valhalla", "Action RPG", 85, 130, "Moderat", 5060, "Nominated", "Mature (18+)", "Mostly Positive"),

        # Soulslike
        SoulsLike("Elden Ring", "Soulslike", 100, 60, "Hardcore", 5070, "GOTY Winner (300+ Awards)", "Mature (18+)", "Overwhelmingly Positive"),
        SoulsLike("Black Myth: Wukong", "Soulslike", 40, 130, "Hardcore", 5080, "Players' Voice / Awards", "Mature (18+)", "Overwhelmingly Positive"),
        SoulsLike("Lies of P", "Soulslike", 35, 50, "Hardcore", 5060, "Nominated", "Mature (18+)", "Very Positive"),
        SoulsLike("The First Berserker", "Soulslike", 40, 45, "Hardcore", 5060, "Released", "Mature (18+)", "Very Positive"),
        SoulsLike("Dark Souls III", "Soulslike", 45, 25, "Hardcore", 5050, "Golden Joystick GOTY", "Mature (18+)", "Overwhelmingly Positive"),
        SoulsLike("Bloodborne", "Soulslike", 40, 35, "Hardcore", 5050, "Nominated", "Mature (18+)", "Overwhelmingly Positive"),
        SoulsLike("Sekiro", "Soulslike", 35, 25, "Hardcore", 5060, "GOTY Winner", "Mature (18+)", "Overwhelmingly Positive"),
        SoulsLike("Demon's Souls", "Soulslike", 30, 65, "Hardcore", 5060, "Best Art / Remaster Awards", "Teen (13+)", "Very Positive"),
        SoulsLike("Nioh 2", "Soulslike", 75, 85, "Hardcore", 5060, "Nominated", "Mature (18+)", "Very Positive"),
        SoulsLike("Lords of the Fallen", "Soulslike", 35, 45, "Hardcore", 5070, "Nominated", "Mature (18+)", "Mostly Positive"),

        # Action-Adventure
        ActionAdventure("Hollow Knight", "Metroidvania", 40, 9, "Hard", 5050, "Indie Awards", "Teen (13+)", "Overwhelmingly Positive"),
        ActionAdventure("Stellar Blade", "Action-Hack", 30, 50, "Moderat", 5070, "Nominated", "Mature (18+)", "Very Positive"),
        ActionAdventure("God of War Ragnarok", "Action-Adventure", 40, 190, "Moderat", 5060, "Innovation in Accessibility / Awards", "Mature (18+)", "Overwhelmingly Positive"),
        ActionAdventure("Devil May Cry 5", "Action-Hack", 15, 35, "Hard", 5060, "Best Action", "Mature (18+)", "Overwhelmingly Positive"),
        ActionAdventure("Bayonetta 3", "Action-Hack", 15, 15, "Hard", 5050, "Best Action Winner", "Mature (18+)", "Very Positive"),
        ActionAdventure("Metroid Dread", "Metroidvania", 12, 5, "Hard", 5050, "Best Action Winner", "Teen (13+)", "Very Positive"),
        ActionAdventure("Ori and the Will", "Metroidvania", 15, 15, "Moderat", 5050, "Nominated", "Teen (13+)", "Overwhelmingly Positive"),
        ActionAdventure("Control", "Action-Adventure", 20, 45, "Moderat", 5060, "Nominated", "Mature (18+)", "Very Positive"),
        ActionAdventure("Batman: Arkham City", "Action-Adventure", 20, 20, "Moderat", 5050, "GOTY Winner", "Teen (13+)", "Overwhelmingly Positive"),
        ActionAdventure("Tomb Raider", "Action-Adventure", 15, 15, "Moderat", 5050, "Nominated", "Mature (18+)", "Very Positive"),
    ]

# Initialize PostgreSQL and seed the database on first run.
repository = PostgresGameRepository()
startup_warning = None
try:
    repository.initialize()
    games = repository.load_all()
    if not games:
        repository.add_games(all_games)
        games = repository.load_all()
except Exception as error:
    repository = None
    games = all_games
    startup_warning = (
        "Nu s-a putut conecta la PostgreSQL. Aplicația va rula temporar fără "
        f"salvare în baza de date.\n\nDetalii: {error}"
    )

model = GameModel(games, repository)
presenter = GamePresenter(model)
app = GameView(games)

# Link the view back to the presenter and launch
presenter.set_view(app)
if startup_warning:
    app.after(
        250,
        lambda: messagebox.showwarning(
            "PostgreSQL indisponibil", startup_warning, parent=app
        ),
    )
app.mainloop()

