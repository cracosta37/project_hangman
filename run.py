from pathlib import Path

from hangman.view.console_view import ConsoleView
from hangman.controller.game_controller import GameController
from hangman.services.word_repository import WordRepository
from hangman import constants

BASE_DIR = Path(__file__).resolve().parent


def run() -> None:
    """Composition root: wire the concrete dependencies and start the game."""
    
    view = ConsoleView()
    word_repo = WordRepository(BASE_DIR / "hangman" / "data" / "word_bank.json")
    controller = GameController(view=view, constants_module=constants, word_repo=word_repo)
    controller.start()


if __name__ == "__main__":
    run()