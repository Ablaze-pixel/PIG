from model.game_model import GameModel
from model.video_games.ActionAdventure import ActionAdventure
from model.video_games.OpenWorld import OpenWorldRPG
from model.video_games.SoulsLike import SoulsLike


class GamePresenter:
  def __init__(self, model: GameModel):
    self.model = model
    self.view = None

  def set_view(self, view):
    self.view = view
    self.view.set_callbacks(
        self.handle_add_game,
        self.handle_edit_game,
        self.handle_delete_game,
        self.handle_sort,
    )
    self.view.display_data("Lista jocurilor", self.model.get_games())

  def create_game(self, game_data):
    game_classes = {
        "Action-Adventure": ActionAdventure,
        "Open World RPG": OpenWorldRPG,
        "Soulslike": SoulsLike,
    }
    game_class = game_classes[game_data["category"]]
    game = game_class(
        game_data["title"],
        game_data["genre"],
        game_data["hours"],
        game_data["storage_gb"],
        game_data["difficulty"],
        game_data["power_needed"],
        game_data["goty_awards"],
        game_data["age_restriction"],
        game_data["reviews"],
    )
    game.image_name = game_data.get("image_name", "")
    return game

  def handle_add_game(self, game_data):
    try:
      self.model.add_game(self.create_game(game_data))
    except Exception as error:
      self.view.show_error(f"Jocul nu a putut fi salvat.\n{error}")
      return
    self.view.display_data("Lista jocurilor", self.model.get_games())

  def handle_edit_game(self, existing_game, game_data):
    updated_game = self.create_game(game_data)
    try:
      self.model.update_game(existing_game, updated_game)
    except Exception as error:
      self.view.show_error(f"Modificările nu au putut fi salvate.\n{error}")
      return
    self.view.display_data("Lista jocurilor", self.model.get_games())

  def handle_delete_game(self, game):
    try:
      self.model.remove_game(game)
    except Exception as error:
      self.view.show_error(f"Jocul nu a putut fi șters.\n{error}")
      return
    self.view.display_data("Lista jocurilor", self.model.get_games())

  def handle_sort(self, sort_key):
    sort_methods = {
        "hours": self.model.sort_by_hours,
        "gb": self.model.sort_by_gb,
        "name": self.model.sort_by_name,
    }
    order = sort_methods[sort_key]()
    labels = {
        "hours": "durata",
        "gb": "spațiul necesar",
        "name": "nume",
    }
    self.view.display_data(
        f"Jocuri sortate după {labels[sort_key]} ({order})",
        self.model.get_games(),
    )