class View:
    """Abstract interface for user interaction.

    Deliberately not an ABC: any object exposing these 9 methods satisfies
    the contract (duck typing), even without inheriting from this class.
    """

    def display(self, message: str) -> None:
        raise NotImplementedError

    def show_title(self) -> None:
        raise NotImplementedError
    
    def prompt(self, message: str) -> str:
        raise NotImplementedError

    def prompt_hidden(self, message: str) -> str:
        raise NotImplementedError

    def pause(self, message: str = "Press Enter to continue...") -> None:
        raise NotImplementedError

    def clear(self) -> None:
        raise NotImplementedError

    def show_word(self, word_state: list[str]) -> None:
        raise NotImplementedError

    def show_health(self, hangman_figure: str) -> None:
        raise NotImplementedError

    def get_choice(self, options: list[str]) -> str:
        raise NotImplementedError