import os

import psycopg2

from model.video_games.ActionAdventure import ActionAdventure
from model.video_games.OpenWorld import OpenWorldRPG
from model.video_games.SoulsLike import SoulsLike


class PostgresGameRepository:
    SORT_COLUMNS = {
        "hours": "hours",
        "gb": "storage_gb",
        "name": "LOWER(title)",
    }
    GAME_TYPES = {
        "ActionAdventure": ActionAdventure,
        "OpenWorldRPG": OpenWorldRPG,
        "SoulsLike": SoulsLike,
    }

    def __init__(self, connection_parameters=None):
        self.connection_parameters = connection_parameters or {
            "host": os.getenv("PGHOST", "localhost"),
            "port": os.getenv("PGPORT", "5432"),
            "dbname": os.getenv("PGDATABASE", "postgres"),
            "user": os.getenv("PGUSER", "postgres"),
            "password": os.getenv("PGPASSWORD", ""),
        }

    def _connect(self):
        return psycopg2.connect(**self.connection_parameters)

    def initialize(self):
        connection = self._connect()
        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        f"""
                        CREATE TABLE IF NOT EXISTS games (
                            game_id BIGSERIAL PRIMARY KEY,
                            game_type TEXT NOT NULL,
                            title TEXT NOT NULL,
                            genre TEXT NOT NULL,
                            hours INTEGER NOT NULL CHECK (hours >= 0),
                            storage_gb INTEGER NOT NULL CHECK (storage_gb >= 0),
                            difficulty TEXT NOT NULL,
                            power_needed INTEGER NOT NULL CHECK (power_needed >= 0),
                            goty_awards TEXT NOT NULL,
                            age_restriction TEXT NOT NULL,
                            reviews TEXT NOT NULL,
                            image_name TEXT
                        )
                        """
                    )
                    cursor.execute(
                        "ALTER TABLE games ADD COLUMN IF NOT EXISTS image_name TEXT"
                    )
        finally:
            connection.close()

    def load_all(self):
        return self._load_games("game_id ASC")

    def load_sorted(self, sort_key, descending):
        if sort_key not in self.SORT_COLUMNS:
            raise ValueError(f"Unsupported sort key: {sort_key}")
        direction = "DESC" if descending else "ASC"
        order_by = f"{self.SORT_COLUMNS[sort_key]} {direction}, game_id ASC"
        return self._load_games(order_by)

    def _load_games(self, order_by):
        connection = self._connect()
        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        f"""
                        SELECT game_id, game_type, title, genre, hours, storage_gb,
                               difficulty, power_needed, goty_awards,
                               age_restriction, reviews, image_name
                        FROM games
                        ORDER BY {order_by}
                        """
                    )
                    rows = cursor.fetchall()
            games = []
            for row in rows:
                game_id, game_type, title, genre, hours, storage_gb, difficulty, power, awards, age, reviews, image_name = row
                game_class = self.GAME_TYPES[game_type]
                game = game_class(
                    title,
                    genre,
                    hours,
                    storage_gb,
                    difficulty,
                    power,
                    awards,
                    age,
                    reviews,
                )
                game.database_id = game_id
                game.image_name = image_name
                games.append(game)
            return games
        finally:
            connection.close()

    def add_game(self, game):
        connection = self._connect()
        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO games (
                            game_type, title, genre, hours, storage_gb, difficulty,
                            power_needed, goty_awards, age_restriction, reviews,
                            image_name
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        RETURNING game_id
                        """,
                        self._game_values(game),
                    )
                    game.database_id = cursor.fetchone()[0]
        finally:
            connection.close()

    def add_games(self, games):
        connection = self._connect()
        try:
            with connection:
                with connection.cursor() as cursor:
                    for game in games:
                        cursor.execute(
                            """
                            INSERT INTO games (
                                game_type, title, genre, hours, storage_gb, difficulty,
                                power_needed, goty_awards, age_restriction, reviews,
                                image_name
                            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                            RETURNING game_id
                            """,
                            self._game_values(game),
                        )
                        game.database_id = cursor.fetchone()[0]
        finally:
            connection.close()

    def update_game(self, existing_game, updated_game):
        if getattr(existing_game, "database_id", None) is None:
            self.add_game(updated_game)
            return

        connection = self._connect()
        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        UPDATE games
                        SET game_type = %s, title = %s, genre = %s, hours = %s,
                            storage_gb = %s, difficulty = %s, power_needed = %s,
                            goty_awards = %s, age_restriction = %s, reviews = %s,
                            image_name = %s
                        WHERE game_id = %s
                        """,
                        self._game_values(updated_game)
                        + (existing_game.database_id,),
                    )
                    updated_game.database_id = existing_game.database_id
        finally:
            connection.close()

    def remove_game(self, game):
        game_id = getattr(game, "database_id", None)
        if game_id is None:
            return
        connection = self._connect()
        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute("DELETE FROM games WHERE game_id = %s", (game_id,))
        finally:
            connection.close()

    @staticmethod
    def _game_values(game):
        return (
            type(game).__name__,
            game.title,
            game.genre,
            game.get_hours(),
            game.get_storage_gb(),
            game.difficulty,
            game.get_power_needed(),
            game.goty_awards,
            game.age_restriction,
            game.reviews,
            getattr(game, "image_name", None),
        )