import pytest
from adlab.algorithms.simulator import forecast


def test_limits():
    args = (4000, 20000, 40, .02, .04, 180)
    assert forecast(*args, 0)["订单"] == 80
    first = forecast(*args, 1)
    assert first["点击"] == pytest.approx(first["触达人数"] * .02)
    assert forecast(0, *args[1:], .25)["ROAS"] is None
    assert forecast(*args, .25)["订单"] < 80
    with pytest.raises(ValueError):
        forecast(*args, -1)


def test_compare():
    from streamlit.testing.v1 import AppTest
    from pathlib import Path
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=20).run()
    app.radio[0].set_value("simulator").run()
    app.button[0].click().run()
    app.slider[0].set_value(30000).run()
    assert not app.exception
    assert list(app.dataframe[0].value.loc["预算"]) == [30000, 20000]
