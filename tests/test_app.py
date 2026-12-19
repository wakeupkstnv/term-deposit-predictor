"""Smoke tests: the app starts, loads the saved model, predicts and plays the game."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def run_app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    return at


def click(at: AppTest, key: str) -> AppTest:
    at.button(key=key).click().run()
    assert not at.exception
    return at


def prediction(at: AppTest) -> str:
    click(at, "predict")
    cards = [m.value for m in at.markdown if "Chance of subscribing" in m.value]
    assert len(cards) == 1
    return cards[0]


def example_button(at: AppTest, name: str):
    return next(b for b in at.button if b.label == name)


def test_typical_client_will_not_subscribe():
    assert "Will not subscribe" in prediction(run_app())


def test_returning_customer_will_subscribe():
    at = run_app()
    example_button(at, "Returning customer").click().run()
    assert at.session_state.poutcome == "success"
    assert "Will subscribe" in prediction(at)


def test_history_fields_survive_being_hidden():
    at = run_app()
    example_button(at, "Returning customer").click().run()
    example_button(at, "Typical client").click().run()
    assert "Will not subscribe" in prediction(at)


def test_all_three_tabs_render():
    at = run_app()
    assert [t.label for t in at.tabs] == ["Predict", "Our data", "Guess game"]
    assert len(at.get("vega_lite_chart")) == 7


def test_game_round_updates_score_and_moves_on():
    at = run_app()
    first = at.session_state.game_client
    click(at, "guess_yes")
    assert at.session_state.game_rounds == 1
    assert at.session_state.game_you in (0, 1)
    assert any("this client" in m.value for m in at.markdown)

    click(at, "game_next")
    assert at.session_state.game_guess is None
    assert at.session_state.game_rounds == 1

    click(at, "guess_no")
    click(at, "game_reset")
    assert at.session_state.game_rounds == 0
    assert first is not None


def test_answer_stays_and_follows_field_changes():
    at = run_app()
    prediction(at)
    at.number_input(key="balance").set_value(250000).run()
    assert not at.exception
    assert at.session_state.balance == 250000
    assert any("Chance of subscribing" in m.value for m in at.markdown)
