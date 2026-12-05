"""Check calculations, saving, unlimited kudos, and stopwatch behavior."""

import pytest

from study_tracker import (
    add_post, add_user, give_kudos, load_data, personal_records, save_data,
    session_statistics, start_timer, switch_timer, timer_values,
)


def make_store():
    return {"users": ["Riley", "Sam"], "posts": []}


def test_statistics_separates_studying_from_breaks():
    stats = session_statistics(48, [5, 7])
    assert stats["elapsed_minutes"] == 60
    assert stats["study_minutes"] == 48
    assert stats["break_count"] == 2
    assert stats["break_minutes"] == 12


def test_zero_breaks_have_zero_duration():
    stats = session_statistics(30, [])
    assert stats["break_count"] == 0
    assert stats["break_minutes"] == 0
    assert stats["elapsed_minutes"] == 30


def test_invalid_durations_are_rejected():
    cases = [
        (0, []), (-10, []), (float("nan"), []), (float("inf"), []),
        (30, [-1]), (30, [0]), (30, [float("nan")]), (30, [float("inf")]),
    ]
    for minutes, breaks in cases:
        with pytest.raises(ValueError):
            session_statistics(minutes, breaks)


def test_longest_record_uses_active_minutes_and_only_its_owner():
    data = make_store()
    add_post(data, "Riley", "COGS 18", "Homework", 5, [])
    add_post(data, "Riley", "COGS 18", "Homework", 40, [100], 2)
    add_post(data, "Riley", "COGS 18", "Finals prep", 60, [6], 1)
    add_post(data, "Sam", "COGS 18", "Homework", 100, [])
    assert personal_records(data, "Riley") == {
        "longest": 60, "sessions": 3, "total_minutes": 105, "kudos": 0,
    }
    assert personal_records(data, "Sam")["longest"] == 100


def test_short_sessions_count_and_empty_profiles_have_zero_record():
    data = make_store()
    add_post(data, "Riley", "COGS 18", "Homework", 5, [])
    add_post(data, "Riley", "COGS 18", "Homework", 5, [1])
    assert personal_records(data, "Riley")["longest"] == 5
    assert personal_records(data, "Sam")["longest"] == 0


def test_repeated_kudos_increase_and_cannot_be_undone():
    data = make_store()
    post = add_post(data, "Riley", "COGS 18", "Homework", 30, [])
    for expected in range(1, 6):
        assert give_kudos(data, "Sam", post["id"]) == expected
    assert post["kudos"] == 5
    assert personal_records(data, "Riley")["kudos"] == 5
    with pytest.raises(ValueError):
        give_kudos(data, "Riley", post["id"])
    with pytest.raises(ValueError):
        give_kudos(data, "Unknown", post["id"])
    with pytest.raises(ValueError):
        give_kudos(data, "Sam", 999)
    assert post["kudos"] == 5


def test_profile_names_and_storage_survive_reload(tmp_path):
    path = tmp_path / "data.json"
    data = load_data(path)
    assert add_user(data, " Riley ") == "Riley"
    assert add_user(data, "riley") == "Riley"
    add_user(data, "Sam")
    add_user(data, "Zoë")
    post = add_post(data, "Riley", "COGS 18", "Homework", 30, [4], 1,
                    "Finished 🎓")
    give_kudos(data, "Sam", post["id"])
    give_kudos(data, "Sam", post["id"])
    save_data(data, path)
    assert load_data(path) == data
    with pytest.raises(ValueError):
        add_user(data, "  ")


def test_bad_posts_do_not_enter_the_feed():
    data = make_store()
    for username, course, assignments in [
        ("Unknown", "COGS 18", 0), ("Riley", "", 0),
        ("Riley", "COGS 18", -1), ("Riley", "COGS 18", 1.5),
    ]:
        with pytest.raises(ValueError):
            add_post(data, username, course, "Homework", 30, [], assignments)
    assert data["posts"] == []


def test_timer_tracks_multiple_breaks_without_double_counting():
    timer = start_timer(now=0)
    switch_timer(timer, now=600)
    assert timer_values(timer, now=660) == (10, [1])
    assert timer_values(timer, now=660) == (10, [1])
    switch_timer(timer, now=720)
    switch_timer(timer, now=1020)
    switch_timer(timer, now=1080)
    assert timer_values(timer, now=1200) == (17, [2, 1])


def test_timer_can_finish_during_a_break():
    timer = start_timer(now=0)
    switch_timer(timer, now=1800)
    assert timer_values(timer, now=1920) == (30, [2])
    with pytest.raises(ValueError):
        timer_values(timer, now=1700)
