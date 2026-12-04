import pytest
from unittest.mock import patch, Mock

from hangman.controller.game_controller import GameController


# ==========================================================
# FIXTURES: CORE FACTORIES
# ==========================================================

@pytest.fixture
def view_factory():
    def _factory():
        view = Mock()

        view.prompt.return_value = ""
        view.prompt_hidden.return_value = ""
        view.display.return_value = None
        view.clear.return_value = None
        view.pause.return_value = None
        view.show_title.return_value = None
        view.show_health.return_value = None
        view.show_word.return_value = None
        view.get_choice.return_value = "1"

        return view
    return _factory


@pytest.fixture
def game_factory():
    def _factory():
        game = Mock()

        game.set_word.return_value = {"ok": True}
        game.create_players.return_value = {"ok": True}
        game.reset_for_new_round.return_value = {"ok": True}

        game.is_game_over.return_value = True
        game.remaining_players = 1
        game.n_players = 1
        game.remaining_spaces = 1

        player = Mock()
        player.name = "Alice"
        player.is_alive.return_value = True

        game.get_player.return_value = player
        game.get_visible_word.return_value = "_ _ _"
        game.word_label.return_value = "word"

        return game
    return _factory


@pytest.fixture
def word_repo_factory():
    def _factory():
        repo = Mock()
        repo.get_by_difficulty.return_value = "TEST"
        return repo
    return _factory


@pytest.fixture
def controller_factory(view_factory, game_factory, word_repo_factory):
    def _factory():
        view = view_factory()
        controller = GameController(
            view=view,
            constants_module=Mock(),
            word_repo=word_repo_factory(),
        )

        controller.game = game_factory()

        return controller, view
    return _factory


# ==========================================================
# CONFIGURATION METHODS
# ==========================================================

@pytest.mark.parametrize(
    "inputs, expected",
    [
        (["Y"], True),              # Accept normalization
        (["N"], False),             # Decline normalization
        (["invalid", "Y"], True),   # Invalid input followed by valid acceptance
    ],
)
def test_choose_normalization(controller_factory, inputs, expected):
    controller, view = controller_factory()
    view.prompt.side_effect = inputs

    result = controller.choose_normalization()

    assert result is expected


@pytest.mark.parametrize(
    "inputs, expected",
    [
        (["1"], "1"),       # Valid choice
        (["2"], "2"),       # Valid choice
        (["x", "2"], "2"),  # Invalid input followed by valid choice
    ],
)
def test_choose_word_source(controller_factory, inputs, expected):
    controller, view = controller_factory()
    view.prompt.side_effect = inputs

    result = controller.choose_word_source()

    assert result == expected


@pytest.mark.parametrize(
    "inputs, expected",
    [
        (["easy"], "EASY"),                 # Valid choice in lowercase
        (["HARD"], "HARD"),                 # Valid choice in uppercase
        (["wrong", "medium"], "MEDIUM"),    # Invalid input followed by valid choice
    ],
)
def test_choose_difficulty(controller_factory, inputs, expected):
    controller, view = controller_factory()
    view.prompt.side_effect = inputs

    result = controller.choose_difficulty()

    assert result == expected


@pytest.mark.parametrize(
    "inputs, expected",
    [
        (["Y"], True),              # Accept reset session
        (["N"], False),             # Decline reset session
        (["invalid", "N"], False),  # Invalid input followed by valid decline
    ],
)
def test_choose_reset_session(controller_factory, inputs, expected):
    controller, view = controller_factory()
    view.prompt.side_effect = inputs

    result = controller.choose_reset_session()

    assert result is expected


# ==========================================================
# ERROR DETECTION
# ==========================================================

def test_is_exhaustion_error_detects_correct_message(controller_factory):
    controller, _ = controller_factory()

    error = ValueError("No unused words remaining in repository")

    assert controller._is_exhaustion_error(error) is True


def test_is_exhaustion_error_rejects_other_errors(controller_factory):
    controller, _ = controller_factory()

    error = ValueError("Some other error")

    assert controller._is_exhaustion_error(error) is False


# ==========================================================
# SETUP GAME (CONFIGURATION FLOW)
# ==========================================================

def test_setup_game_retries_invalid_player_count(controller_factory):
    controller, view = controller_factory()

    mock_game = Mock()
    mock_game.set_word.return_value = {"ok": True}
    mock_game.create_players.return_value = {"ok": True}

    with patch("hangman.controller.game_controller.Game", return_value=mock_game):
        view.prompt.side_effect = [
            "Y",   # normalization
            "1",   # word source
            "0",   # invalid players
            "2",   # valid players
            "Alice",
            "Bob",
        ]

        view.prompt_hidden.return_value = "word"

        controller.setup_game()

    mock_game.create_players.assert_called_with(["Alice", "Bob"])


def test_setup_game_retries_invalid_word(controller_factory):
    controller, view = controller_factory()

    mock_game = Mock()
    mock_game.set_word.side_effect = [
        {"ok": False, "error": "Invalid"},
        {"ok": True},
    ]
    mock_game.create_players.return_value = {"ok": True}

    with patch("hangman.controller.game_controller.Game", return_value=mock_game):
        view.prompt.side_effect = ["Y", "1", "1", "Alice"]
        view.prompt_hidden.side_effect = ["bad", "good"]

        controller.setup_game()

    assert mock_game.set_word.call_count == 2


def test_setup_game_automatic_word_selection(controller_factory):
    controller, view = controller_factory()

    mock_game = Mock()
    mock_game.set_word.return_value = {"ok": True}
    mock_game.create_players.return_value = {"ok": True}

    controller.word_repo.get_by_difficulty.return_value = "TEST"

    with patch("hangman.controller.game_controller.Game", return_value=mock_game):
        view.prompt.side_effect = ["Y", "2", "easy", "1", "Alice"]

        controller.setup_game()

    controller.word_repo.get_by_difficulty.assert_called_with("EASY")

def test_setup_game_retries_invalid_player_input(controller_factory):
    controller, view = controller_factory()

    mock_game = Mock()
    mock_game.set_word.return_value = {"ok": True}
    mock_game.create_players.return_value = {"ok": True}

    with patch("hangman.controller.game_controller.Game", return_value=mock_game):
        view.prompt.side_effect = [
            "Y", "1",
            "abc",   # invalid
            "1",     # valid
            "Alice"
        ]
        view.prompt_hidden.return_value = "word"

        controller.setup_game()

    view.display.assert_any_call("Invalid input. Please enter an integer.\n")


def test_setup_game_rejects_duplicate_player_names(controller_factory):
    controller, view = controller_factory()

    mock_game = Mock()
    mock_game.set_word.return_value = {"ok": True}
    mock_game.create_players.return_value = {"ok": True}

    with patch("hangman.controller.game_controller.Game", return_value=mock_game):
        view.prompt.side_effect = [
            "Y", "1",
            "2",
            "Alice",
            "Alice",  # duplicate
            "Bob"
        ]
        view.prompt_hidden.return_value = "word"

        controller.setup_game()

    view.display.assert_any_call(
        "That name is already taken. Please choose another name.\n"
    )


def test_setup_game_sets_single_player_flag(controller_factory):
    controller, view = controller_factory()

    mock_game = Mock()
    mock_game.set_word.return_value = {"ok": True}
    mock_game.create_players.return_value = {"ok": True}

    with patch("hangman.controller.game_controller.Game", return_value=mock_game):
        view.prompt.side_effect = [
            "Y", "1",
            "1",     # one player
            "Alice"
        ]
        view.prompt_hidden.return_value = "word"

        controller.setup_game()

    assert controller.single_player is True


def test_setup_game_multi_player_prompt(controller_factory):
    controller, view = controller_factory()

    mock_game = Mock()
    mock_game.set_word.return_value = {"ok": True}
    mock_game.create_players.return_value = {"ok": True}

    with patch("hangman.controller.game_controller.Game", return_value=mock_game):
        view.prompt.side_effect = [
            "Y", "1",
            "2",
            "Alice",
            "Bob"
        ]
        view.prompt_hidden.return_value = "word"

        controller.setup_game()

    view.prompt.assert_any_call("Please insert the name of player 1: ")


def test_setup_game_single_player_prompt(controller_factory):
    controller, view = controller_factory()

    mock_game = Mock()
    mock_game.set_word.return_value = {"ok": True}
    mock_game.create_players.return_value = {"ok": True}

    with patch("hangman.controller.game_controller.Game", return_value=mock_game):
        view.prompt.side_effect = [
            "Y", "1",
            "1",
            "Alice"
        ]
        view.prompt_hidden.return_value = "word"

        controller.setup_game()

    view.prompt.assert_any_call("Please insert the name of the player: ")


# ==========================================================
# GAME LOOP (MAIN CONTROL FLOW)
# ==========================================================

def test_run_game_loop_skips_eliminated_player(controller_factory):
    controller, _ = controller_factory()

    dead_player = Mock()
    dead_player.is_alive.return_value = False

    controller.game.get_player.return_value = dead_player
    controller.game.is_game_over.side_effect = [False, True]

    # If no crash → behavior is correct
    controller.run_game_loop()


def test_run_game_loop_displays_player_label(controller_factory):
    controller, view = controller_factory()

    controller.game.is_game_over.side_effect = [False, True]
    view.prompt.return_value = "1"

    controller.handle_letter_guess = Mock(return_value={
        "correct": False,
        "game_won": False
    })

    controller.run_game_loop()

    view.display.assert_any_call("Player: Alice.\n")


def test_run_game_loop_letter_triggers_word_guess_option(controller_factory):
    controller, view = controller_factory()

    controller.game.is_game_over.side_effect = [False, True]

    controller.handle_letter_guess = Mock(return_value={
        "correct": True,
        "game_won": False
    })

    controller.handle_word_guess = Mock(return_value={
        "correct": False,
        "game_won": False
    })

    view.prompt.side_effect = [
        "1",  # choose letter
        "Y",  # choose to guess word
    ]

    controller.run_game_loop()

    controller.handle_word_guess.assert_called()


def test_run_game_loop_all_players_eliminated(controller_factory):
    controller, view = controller_factory()

    controller.single_player = False
    controller.game.is_game_over.return_value = False
    controller.game.remaining_players = 0

    controller.run_game_loop()

    view.display.assert_any_call("All players have been eliminated.\n")
    view.display.assert_any_call("    GAME OVER\n")


def test_run_game_loop_single_player_game_over(controller_factory):
    controller, view = controller_factory()

    controller.single_player = True
    controller.game.is_game_over.return_value = False
    controller.game.remaining_players = 0

    controller.run_game_loop()

    view.display.assert_any_call("    GAME OVER\n")

    for call in view.display.call_args_list:
        assert "All players have been eliminated" not in call.args[0]


def test_run_game_loop_exits_when_game_over(controller_factory):
    controller, view = controller_factory()

    controller.game.is_game_over.return_value = True

    controller.run_game_loop()

    view.pause.assert_called()


def test_run_game_loop_handles_winner(controller_factory):
    controller, view = controller_factory()

    controller.game.is_game_over.side_effect = [False, True]
    controller.game.remaining_players = 1

    controller.handle_letter_guess = Mock(return_value={
        "game_won": True,
        "winner": 0,
    })

    view.prompt.return_value = "1"

    controller.run_game_loop()

    view.clear.assert_called()
    view.display.assert_any_call("Congratulations, Alice! You won!\n")


# ==========================================================
# LETTER HANDLER
# ==========================================================

def test_handle_letter_guess_correct(controller_factory):
    controller, view = controller_factory()

    controller.game.guess_letter.return_value = {
        "ok": True,
        "correct": True,
        "times": 2,
    }

    view.prompt.return_value = "a"

    result = controller.handle_letter_guess(0)

    assert result["correct"] is True
    view.display.assert_called()


def test_handle_letter_guess_incorrect_not_eliminated(controller_factory):
    controller, view = controller_factory()

    controller.game.guess_letter.return_value = {
        "ok": True,
        "correct": False,
        "eliminated": False,
    }

    view.prompt.return_value = "z"

    result = controller.handle_letter_guess(0)

    assert result["correct"] is False

    view.display.assert_any_call("Sorry, the letter 'Z' is not in the word.\n")

    for call in view.display.call_args_list:
        assert "has been eliminated" not in call.args[0]

    view.pause.assert_called()


def test_handle_letter_guess_incorrect_and_eliminated(controller_factory):
    controller, view = controller_factory()

    controller.single_player = False
    controller.game.guess_letter.return_value = {
        "ok": True,
        "correct": False,
        "eliminated": True,
    }

    view.prompt.return_value = "z"

    result = controller.handle_letter_guess(0)

    assert result["correct"] is False
    view.display.assert_any_call("Alice has been eliminated.\n")


def test_handle_letter_guess_single_player_elimination(controller_factory):
    controller, view = controller_factory()

    controller.single_player = True

    controller.game.guess_letter.return_value = {
        "ok": True,
        "correct": False,
        "eliminated": True,
    }

    view.prompt.return_value = "z"

    controller.handle_letter_guess(0)

    view.display.assert_any_call("You have been eliminated.\n")


def test_handle_letter_guess_repeat_retry(controller_factory):
    controller, view = controller_factory()

    controller.game.guess_letter.side_effect = [
        {"repeat": True, "error": "Repeated"},
        {"ok": True, "correct": True, "times": 1},
    ]

    view.prompt.side_effect = ["a", "b"]

    result = controller.handle_letter_guess(0)

    assert result["correct"] is True


def test_handle_letter_guess_non_recoverable_error(controller_factory):
    controller, view = controller_factory()

    controller.game.guess_letter.return_value = {
        "ok": False,
        "repeat": False,
        "error": "Invalid",
    }

    view.prompt.return_value = "!"

    result = controller.handle_letter_guess(0)

    assert result["ok"] is False
    view.pause.assert_called()


# ==========================================================
# WORD HANDLER
# ==========================================================

def test_handle_word_guess_correct(controller_factory):
    controller, view = controller_factory()

    controller.game.guess_word.return_value = {
        "ok": True,
        "correct": True,
    }

    view.prompt.return_value = "test"

    result = controller.handle_word_guess(0)

    assert result["correct"] is True


def test_handle_word_guess_incorrect_not_eliminated(controller_factory):
    controller, view = controller_factory()

    controller.game.guess_word.return_value = {
        "ok": True,
        "correct": False,
        "eliminated": False,
    }

    view.prompt.return_value = "wrong"

    result = controller.handle_word_guess(0)

    assert result["correct"] is False

    view.display.assert_any_call("Sorry, 'WRONG' is not the correct word.\n")

    for call in view.display.call_args_list:
        assert "has been eliminated" not in call.args[0]

    view.pause.assert_called()


def test_handle_word_guess_incorrect_and_eliminated(controller_factory):
    controller, view = controller_factory()

    controller.single_player = False
    controller.game.guess_word.return_value = {
        "ok": True,
        "correct": False,
        "eliminated": True,
    }

    view.prompt.return_value = "wrong"

    result = controller.handle_word_guess(0)

    assert result["correct"] is False
    view.display.assert_any_call("Alice has been eliminated.\n")


def test_handle_word_guess_single_player_elimination(controller_factory):
    controller, view = controller_factory()

    controller.single_player = True

    controller.game.guess_word.return_value = {
        "ok": True,
        "correct": False,
        "eliminated": True,
    }

    view.prompt.return_value = "wrong"

    controller.handle_word_guess(0)

    view.display.assert_any_call("You have been eliminated.\n")


def test_handle_word_guess_repeat_retry(controller_factory):
    controller, view = controller_factory()

    controller.game.guess_word.side_effect = [
        {"repeat": True, "error": "Repeated"},
        {"ok": True, "correct": True},
    ]

    view.prompt.side_effect = ["repeated", "valid"]

    result = controller.handle_word_guess(0)

    assert result["correct"] is True


def test_handle_word_guess_non_recoverable_error(controller_factory):
    controller, view = controller_factory()

    controller.game.guess_word.return_value = {
        "ok": False,
        "repeat": False,
        "error": "Invalid",
    }

    view.prompt.return_value = "invalid!"

    result = controller.handle_word_guess(0)

    assert result["ok"] is False
    view.pause.assert_called()


# ==========================================================
# START METHOD (ENTRY POINT AND HIGH-LEVEL CONTROL FLOW)
# ==========================================================

def test_start_exits_when_user_declines_new_game(controller_factory):
    controller, view = controller_factory()

    controller.setup_game = Mock()
    controller.run_game_loop = Mock()
    controller.exit_game = Mock()

    view.prompt.side_effect = ["N"]

    controller.start()

    controller.exit_game.assert_called_once()


def test_start_retries_invalid_continue_input(controller_factory):
    controller, view = controller_factory()

    controller.setup_game = Mock()
    controller.run_game_loop = Mock()
    controller.exit_game = Mock()

    view.prompt.side_effect = ["invalid", "N"]

    controller.start()

    view.display.assert_any_call("Invalid input. Please choose Y or N.\n")


def test_start_resets_word_session(controller_factory):
    controller, view = controller_factory()

    controller.setup_game = Mock()
    controller.run_game_loop = Mock()

    view.prompt.side_effect = [
        "Y",    # continue
        "Y",    # reset session
        "1",    # word source
        "word", # new word
        "N",    # exit next loop
    ]

    controller.start()

    controller.word_repo.reset_session.assert_called()


def test_start_continue_without_reset(controller_factory):
    controller, view = controller_factory()

    controller.setup_game = Mock()
    controller.run_game_loop = Mock()

    view.prompt.side_effect = [
        "Y",    # continue
        "N",    # do not reset
        "1",    # word source
        "word", # new word
        "N"     # exit next loop
    ]

    controller.start()

    controller.word_repo.reset_session.assert_not_called()


def test_start_exhaustion_exit_option(controller_factory):
    controller, view = controller_factory()

    controller.setup_game = Mock()
    controller.run_game_loop = Mock()

    controller.word_repo.get_by_difficulty.side_effect = ValueError(
        "No unused words remaining"
    )

    view.prompt.side_effect = [
        "Y",      # continue
        "N",      # no reset
        "2",      # automatic
        "easy",   # difficulty
    ]

    view.get_choice.return_value = "3"  # exit

    controller.exit_game = Mock()

    controller.start()

    controller.exit_game.assert_called()