class GameModel:

  def __init__(self, games_list, repository=None):
    self.games = games_list
    self.repository = repository
    self.sort_directions = {"hours": False, "gb": False, "name": False}

  def get_games(self):
    return self.games

  def add_game(self, game):
    if self.repository:
      self.repository.add_game(game)
    self.games.append(game)

  def remove_game(self, game):
    if game in self.games:
      if self.repository:
        self.repository.remove_game(game)
      self.games.remove(game)

  def update_game(self, existing_game, updated_game):
    if existing_game in self.games:
      if self.repository:
        self.repository.update_game(existing_game, updated_game)
      self.games[self.games.index(existing_game)] = updated_game

  def sort_by_hours(self):
    self.sort_directions["hours"] = not self.sort_directions["hours"]
    is_reverse = self.sort_directions["hours"]
    if self.repository:
      self.games[:] = self.repository.load_sorted("hours", is_reverse)
    else:
      self.games.sort(key=lambda g: g.get_hours(), reverse=is_reverse)
    return "Descending" if is_reverse else "Ascending"

  def sort_by_gb(self):
    self.sort_directions["gb"] = not self.sort_directions["gb"]
    is_reverse = self.sort_directions["gb"]
    if self.repository:
      self.games[:] = self.repository.load_sorted("gb", is_reverse)
    else:
      self.games.sort(key=lambda g: g.get_storage_gb(), reverse=is_reverse)
    return "Descending" if is_reverse else "Ascending"

  def sort_by_name(self):
    self.sort_directions["name"] = not self.sort_directions["name"]
    is_reverse = self.sort_directions["name"]
    if self.repository:
      self.games[:] = self.repository.load_sorted("name", is_reverse)
    else:
      self.games.sort(key=lambda g: g.title.lower(), reverse=is_reverse)
    return "Z-A" if is_reverse else "A-Z"