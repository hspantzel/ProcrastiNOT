"""Exercise the real buttons with temporary save files."""

import ipywidgets as w

from notebook_ui import create_app
from study_tracker import load_data


def find_widget(root, description):
    widgets = [root]
    while len(widgets) > 0:
        widget = widgets.pop()
        if getattr(widget, "description", None) == description:
            return widget
        widgets.extend(getattr(widget, "children", []))
    return None


def use_profile(app, username):
    find_widget(app, "Username:").value = username
    find_widget(app, "Use username").click()


def test_profiles_posts_unlimited_kudos_and_reload(tmp_path):
    path = tmp_path / "sessions.json"
    app = create_app(path)
    assert isinstance(app.children[0], w.Image)
    assert app.children[0].format == "png"
    assert len(app.children[0].value) > 0
    use_profile(app, "Riley")
    find_widget(app, "Course:").value = "COGS 18"
    find_widget(app, "Study minutes:").value = 48
    find_widget(app, "Break minutes:").value = "5, 7"
    find_widget(app, "Assignments:").value = 2
    find_widget(app, "Post session").click()
    assert load_data(path)["posts"][0]["study_minutes"] == 48
    assert find_widget(app, "Give kudos").disabled
    find_widget(app, "Give kudos").click()
    assert load_data(path)["posts"][0]["kudos"] == 0
    find_widget(app, "Post session").click()
    assert len(load_data(path)["posts"]) == 1
    use_profile(app, "Sam")
    for expected in range(1, 4):
        find_widget(app, "Give kudos").click()
        assert load_data(path)["posts"][0]["kudos"] == expected
    assert find_widget(app, "Remove kudos") is None
    reopened = create_app(path)
    use_profile(reopened, "Sam")
    find_widget(reopened, "Give kudos").click()
    assert load_data(path)["posts"][0]["kudos"] == 4
    assert load_data(path)["users"] == ["Riley", "Sam"]


def test_stopwatch_controls_lock_profile_and_fill_form(tmp_path, monkeypatch):
    clock = [0]

    def fake_clock():
        return clock[0]

    monkeypatch.setattr("study_tracker.monotonic", fake_clock)
    path = tmp_path / "data.json"
    app = create_app(path)
    assert find_widget(app, "Start").disabled
    use_profile(app, "Riley")
    find_widget(app, "Course:").value = "COGS 18"
    find_widget(app, "Start").click()
    assert find_widget(app, "Username:").disabled
    assert find_widget(app, "Post session").disabled
    clock[0] = 1800
    find_widget(app, "Break").click()
    clock[0] = 2100
    find_widget(app, "Resume").click()
    clock[0] = 2700
    find_widget(app, "Finish").click()
    assert find_widget(app, "Study minutes:").value == 40
    assert float(find_widget(app, "Break minutes:").value) == 5
    assert not find_widget(app, "Username:").disabled
    assert find_widget(app, "Finish").disabled
    find_widget(app, "Post session").click()
    post = load_data(path)["posts"][0]
    assert post["study_minutes"] == 40
    assert post["breaks"] == [5]


def test_finishing_while_on_break_excludes_break_time(tmp_path, monkeypatch):
    clock = [0]

    def fake_clock():
        return clock[0]

    monkeypatch.setattr("study_tracker.monotonic", fake_clock)
    app = create_app(tmp_path / "data.json")
    use_profile(app, "Riley")
    find_widget(app, "Start").click()
    clock[0] = 600
    find_widget(app, "Break").click()
    clock[0] = 900
    find_widget(app, "Finish").click()
    assert find_widget(app, "Study minutes:").value == 10
    assert float(find_widget(app, "Break minutes:").value) == 5
    assert find_widget(app, "Start").disabled is False


def test_invalid_break_input_is_not_saved(tmp_path):
    path = tmp_path / "data.json"
    app = create_app(path)
    use_profile(app, "Riley")
    find_widget(app, "Course:").value = "COGS 18"
    find_widget(app, "Study minutes:").value = 30
    find_widget(app, "Break minutes:").value = "five"
    find_widget(app, "Post session").click()
    assert load_data(path)["posts"] == []
