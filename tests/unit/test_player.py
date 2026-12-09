import pytest
from hangman.model.player import Player


# ======================================================
# CORE FACTORY FIXTURE
# ======================================================

@pytest.fixture
def make_player():
    def _make_player(
        name="Alice",
        max_health=5,
        hangman_states=None
    ):
        if hangman_states is None:
            hangman_states = ["state1", "state2", "state3"]

        return Player(
            name=name,
            max_health=max_health,
            hangman_states=hangman_states
        )

    return _make_player


# ======================================================
# SEMANTIC FIXTURES (STATE-ORIENTED)
# ======================================================

@pytest.fixture
def player(make_player):
    return make_player()


@pytest.fixture
def low_health_player(make_player):
    return make_player(max_health=1)


@pytest.fixture
def dead_player(make_player):
    player = make_player(max_health=1)
    player.lose_health()
    return player


# ======================================================
# CONSTRUCTOR BEHAVIOR
# ======================================================

@pytest.mark.parametrize(
    "name, max_health, states",
    [
        ("Alice", 5, ["s1", "s2"]),         # Valid case with custom states
        ("Player_123", 4, ["a", "b", "c"]), # Valid case with different name and states
        ("Bob", 1, []),                     # Valid case with empty states list
    ]
)
def test_constructor_initializes_attributes(make_player, name, max_health, states):
    player = make_player(name=name, max_health=max_health, hangman_states=states)

    assert player.name == name
    assert player.max_health == max_health
    assert player.health == max_health
    assert player.hangman_states == states


def test_health_starts_equal_to_max_health(player):
    assert player.health == player.max_health


# ======================================================
# HEALTH DECREMENT LOGIC (LOSE_HEALTH)
# ======================================================


def test_lose_health_decrements_by_one(player):
    initial = player.health

    player.lose_health()

    assert player.health == initial - 1


@pytest.mark.parametrize(
    "initial_health, expected_health, expected_return",
    [
        (5, 4, False),  # Valid case with more than 1 health
        (2, 1, False),  # Valid case with exactly 2 health
        (1, 0, True),   # Valid case with exactly 1 health (transition to zero)
        (0, 0, False),  # Valid case with already zero health (should not go negative)
        (-1, 0, False), # Valid case with negative health (should be treated as zero)
    ]
)
def test_lose_health_behavior(make_player, initial_health, expected_health, expected_return):
    player = make_player(max_health=initial_health)

    player.health = initial_health

    result = player.lose_health()

    assert player.health == expected_health
    assert result is expected_return


def test_lose_health_is_idempotent_at_zero(make_player):
    player = make_player(max_health=1)

    player.lose_health() 
    player.lose_health()
    player.lose_health()

    assert player.health == 0


# ======================================================
# HEALTH RESTORE LOGIC (RESTORE_HEALTH)
# ======================================================


def test_restore_health_restores_to_max(player):
    player.lose_health()
    player.lose_health()

    player.restore_health()

    assert player.health == player.max_health


def test_restore_health_is_idempotent_at_full(player):
    player.restore_health()
    player.restore_health()

    assert player.health == player.max_health


def test_restore_health_revives_dead_player(dead_player):
    dead_player.restore_health()

    assert dead_player.health == dead_player.max_health
    assert dead_player.is_alive() is True


# ======================================================
# LIFE STATE LOGIC (IS_ALIVE)
# ======================================================

@pytest.mark.parametrize(
    "health, expected",
    [
        (5, True),  # Valid case with full health
        (3, True),  # Valid case with more than 1 health
        (1, True),  # Valid case with exactly 1 health (still alive)
        (0, False), # Valid case with zero health (not alive)
    ]
)
def test_is_alive(make_player, health, expected):
    player = make_player(max_health=max(health, 1))
    player.health = health

    assert player.is_alive() is expected


def test_is_alive_after_transition(low_health_player):
    low_health_player.lose_health()

    assert low_health_player.is_alive() is False


# ======================================================
# HANGMAN STATE QUERY (CURRENT_HANGMAN_STATE)
# ======================================================

@pytest.mark.parametrize(
    "health, expected",
    [
        (3, "full"),  # Valid case with full health
        (1, "low"),   # Valid case with partial health
        (0, "dead"),  # Valid case with zero health
    ]
)
def test_current_hangman_state_returns_figure_for_health(make_player, health, expected):
    # Index 0 = dead (full figure), highest index = full health (empty gallows)
    player = make_player(max_health=3, hangman_states=["dead", "low", "mid", "full"])
    player.health = health

    assert player.current_hangman_state() == expected


def test_current_hangman_state_tracks_health_changes(make_player):
    player = make_player(max_health=2, hangman_states=["dead", "hurt", "full"])

    assert player.current_hangman_state() == "full"

    player.lose_health()
    assert player.current_hangman_state() == "hurt"

    player.lose_health()
    assert player.current_hangman_state() == "dead"