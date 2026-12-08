from model.interface.interface import VideoGameInterface

class VideoGame(VideoGameInterface):
    def __init__(self, title: str, genre: str, hours: int, storage_gb: int, 
                 difficulty: str, power_needed: int, goty_awards: str, 
                 age_restriction: str, reviews: str):
        self.title = title
        self.genre = genre
        self._hours = hours
        self._storage_gb = storage_gb
        self.difficulty = difficulty
        self._power_needed = power_needed
        self.goty_awards = goty_awards
        self.age_restriction = age_restriction
        self.reviews = reviews

    def get_hours(self) -> int:
        return self._hours
    def set_hours(self, hours: int) -> None:
        self._hours = hours

    def get_storage_gb(self) -> int:
        return self._storage_gb
    def set_storage_gb(self, storage: int) -> None:
        self._storage_gb = storage

    def get_power_needed(self) -> int:
        return self._power_needed
    def set_power_needed(self, power: int) -> None:
        self._power_needed = power