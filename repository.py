import os
import mssql_python


class Repository:

    def __init__(self):
        self.connection_string = os.environ.get("SQL_CONNECTION_STRING")


    def get_connection(self):
        return mssql_python.connect(
            self.connection_string,
            timeout=60
        )


    # Create a new player
    def create(self, data):

        with self.get_connection() as conn:
            with conn.cursor() as cursor:

                cursor.execute(
                    """
                    INSERT INTO Players (name, team, position, number, active)
                    OUTPUT INSERTED.id
                    VALUES (%(name)s, %(team)s, %(position)s, %(number)s, %(active)s)
                    """,
                    {
                        "name": data["name"],
                        "team": data["team"],
                        "position": data["position"],
                        "number": data["number"],
                        "active": data.get("active", True)
                    }
                )

                new_id = cursor.fetchone()[0]

                conn.commit()

                return {
                    "id": new_id,
                    "name": data["name"],
                    "team": data["team"],
                    "position": data["position"],
                    "number": data["number"],
                    "active": data.get("active", True)
                }


    # Get all players
    def get_all(self):

        with self.get_connection() as conn:
            with conn.cursor() as cursor:

                cursor.execute(
                    """
                    SELECT id, name, team, position, number, active
                    FROM Players
                    ORDER BY id
                    """
                )

                rows = cursor.fetchall()

                players = []

                for row in rows:
                    players.append({
                        "id": row[0],
                        "name": row[1],
                        "team": row[2],
                        "position": row[3],
                        "number": row[4],
                        "active": bool(row[5])
                    })

                return players


    # Update a player by ID
    def update(self, player_id, data):

        with self.get_connection() as conn:
            with conn.cursor() as cursor:

                cursor.execute(
                    """
                    SELECT id, name, team, position, number, active
                    FROM Players
                    WHERE id = %(player_id)s
                    """,
                    {
                        "player_id": player_id
                    }
                )

                row = cursor.fetchone()

                if row is None:
                    return None

                current_player = {
                    "id": row[0],
                    "name": row[1],
                    "team": row[2],
                    "position": row[3],
                    "number": row[4],
                    "active": bool(row[5])
                }

                updated_player = {
                    "id": player_id,
                    "name": data.get("name", current_player["name"]),
                    "team": data.get("team", current_player["team"]),
                    "position": data.get("position", current_player["position"]),
                    "number": data.get("number", current_player["number"]),
                    "active": data.get("active", current_player["active"])
                }

                cursor.execute(
                    """
                    UPDATE Players
                    SET
                        name = %(name)s,
                        team = %(team)s,
                        position = %(position)s,
                        number = %(number)s,
                        active = %(active)s
                    WHERE id = %(player_id)s
                    """,
                    {
                        "name": updated_player["name"],
                        "team": updated_player["team"],
                        "position": updated_player["position"],
                        "number": updated_player["number"],
                        "active": updated_player["active"],
                        "player_id": player_id
                    }
                )

                conn.commit()

                return updated_player


    # Delete a player by ID
    def delete(self, player_id):

        with self.get_connection() as conn:
            with conn.cursor() as cursor:

                cursor.execute(
                    """
                    DELETE FROM Players
                    WHERE id = %(player_id)s
                    """,
                    {
                        "player_id": player_id
                    }
                )

                deleted = cursor.rowcount > 0

                conn.commit()

                return deleted


    # Validate all players
    def validate_players(self):

        with self.get_connection() as conn:
            with conn.cursor() as cursor:

                cursor.execute(
                    """
                    UPDATE Players
                    SET active = 0
                    WHERE (number < 0 OR number > 99)
                      AND active = 1
                    """
                )

                updated_count = cursor.rowcount

                conn.commit()

                return updated_count