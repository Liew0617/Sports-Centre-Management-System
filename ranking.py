"""RankingManager data manager."""
from core import RecordManager, valid_name

# MODULE 3 - PLAYER RANKINGS & RATINGS
# Handles player information, wins, losses and ranking points.
# ============================================================
class RankingManager(RecordManager):
    # Sample points awarded for each sport. A loss deducts the listed points.
    SPORT_POINTS = {
        "badminton": (10, 5),
        "futsal": (15, 5),
        "swimming": (12, 4),
        "tennis": (10, 5)
    }

    def __init__(self):
        super().__init__("players.txt",
                         ["Player ID", "Player Name", "Sport",
                          "Wins", "Losses", "Points"])

    def get_unique_sports(self):
        # A set keeps each sport only once, even when many players play it.
        unique_sports = set()
        for player in self.view_records():
            unique_sports.add(player[2].title())
        return sorted(unique_sports)

    def validate_record(self, record):
        if not record[0].isalnum():
            return "Player ID must contain letters or numbers only."
        if not valid_name(record[1]):
            return "Player name must contain letters only."
        if record[2].lower() not in ("badminton", "futsal", "swimming", "tennis"):
            return "Sport must be Badminton, Futsal, Swimming or Tennis."
        for number in range(3, 6):
            if not record[number].isdigit():
                return "Wins, Losses and Points must be whole numbers."
        return ""


# ============================================================
