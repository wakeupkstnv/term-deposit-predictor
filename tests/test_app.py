"""Smoke tests: the app starts, loads the saved model and predicts."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def run_app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    return at


def prediction(at: AppTest) -> str:
    at.button(key="predict").click().run()
    assert not at.exception
    cards = [m.value for m in at.markdown if "Prediction" in m.value]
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
