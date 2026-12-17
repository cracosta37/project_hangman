class Player:
    """Represents a player in the Hangman game."""

    def __init__(self, name: str, max_health: int, hangman_states: list[str]) -> None:
        self.name: str = name
        self.max_health: int = max_health
        self.health: int = max_health
        self.hangman_states: list[str] = hangman_states

    def lose_health(self) -> bool:
        """Lose one health point. Returns True only if this hit eliminates the player."""

        previous = self.health
        self.health = max(0, self.health - 1)
        return previous > 0 and self.health == 0

    def restore_health(self) -> None:
        self.health = self.max_health

    def is_alive(self) -> bool:
        return self.health > 0

    def current_hangman_state(self) -> str:
        """Return the hangman figure for the player's current health."""
        
        return self.hangman_states[self.health]