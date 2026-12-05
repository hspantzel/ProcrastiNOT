"""Functions for tracking and saving study sessions."""

import json
import math
from pathlib import Path
from time import monotonic


def load_data(path):
    """Load the saved users and posts, or start with empty lists.

    Parameters
    ----------
    path : str or pathlib.Path
        File to read or save.

    Returns
    -------
    dict
        Saved users and posts.
    """
    path = Path(path)
    if not path.exists():
        return {"users": [], "posts": []}
    with path.open() as file:
        return json.load(file)


def save_data(data, path):
    """Save the users and posts to a JSON file.

    Parameters
    ----------
    data : dict
        Users and posts to save.
    path : str or pathlib.Path
        File to read or save.

    Returns
    -------
    None
        Updates the save file.
    """
    with open(path, "w") as file:
        json.dump(data, file, indent=2)


def add_user(data, username):
    """Add a username if it isn't already saved.

    Parameters
    ----------
    data : dict
        Users and posts.
    username : str
        Name to use. Uppercase and lowercase match the same user.

    Returns
    -------
    str
        The saved username, between 1 and 24 characters long.
    """
    username = username.strip()
    if not 1 <= len(username) <= 24:
        raise ValueError("Use a username with 1 to 24 characters.")
    for existing in data["users"]:
        if existing.lower() == username.lower():
            return existing
    data["users"].append(username)
    return username


def session_statistics(study_minutes, breaks):
    """Add up study time and break time.

    Parameters
    ----------
    study_minutes : float
        Active study minutes, excluding breaks.
    breaks : list of float
        Minutes spent on each break. May be empty.

    Returns
    -------
    dict
        Study minutes, total time, number of breaks, and break minutes.
    """
    for value in [study_minutes] + list(breaks):
        if not math.isfinite(value) or value <= 0:
            raise ValueError("Study time and each break must be positive.")
    return {
        "study_minutes": study_minutes,
        "elapsed_minutes": study_minutes + sum(breaks),
        "break_count": len(breaks),
        "break_minutes": sum(breaks),
    }


def add_post(data, username, course, activity, minutes, breaks,
             assignments=0, caption=""):
    """Make a post and add it to the feed.

    Parameters
    ----------
    data : dict
        Users and posts.
    username, course, activity : str
        Saved username, course name, and type of work.
    minutes : float
        Active study minutes, excluding breaks.
    breaks : list of float
        Duration of each break in minutes.
    assignments : int, optional
        Number of finished assignments. Must be a whole number >= 0.
    caption : str, optional
        Description of the work completed.

    Returns
    -------
    dict
        New post with a kudos count of zero.
    """
    session_statistics(minutes, breaks)
    if username not in data["users"]:
        raise ValueError("Choose a username first.")
    if not course.strip() or not activity.strip():
        raise ValueError("Enter a course and activity.")
    if type(assignments) is not int or assignments < 0:
        raise ValueError("Assignments must be a nonnegative whole number.")
    post = {
        "id": len(data["posts"]) + 1,
        "username": username,
        "course": course.strip(),
        "activity": activity.strip(),
        "study_minutes": float(minutes),
        "breaks": list(breaks),
        "assignments": assignments,
        "caption": caption.strip(),
        "kudos": 0,
    }
    data["posts"].append(post)
    return post


def give_kudos(data, username, post_id):
    """Add one kudos to another person's post.

    Parameters
    ----------
    data : dict
        Users and posts.
    username : str
        Saved user giving kudos. Cannot be the author of the post.
    post_id : int
        ID of the post receiving kudos.

    Returns
    -------
    int
        New kudos count. The same person can add kudos again.
    """
    if username not in data["users"]:
        raise ValueError("Choose a username first.")
    for post in data["posts"]:
        if post["id"] == post_id:
            if post["username"] == username:
                raise ValueError("Give kudos to someone else's session.")
            post["kudos"] += 1
            return post["kudos"]
    raise ValueError("That post does not exist.")


def personal_records(data, username):
    """Find study totals and the longest session for one user.

    Parameters
    ----------
    data : dict
        Users and posts.
    username : str
        User to find the totals for.

    Returns
    -------
    dict
        Session count, total study minutes, kudos, and longest session.
        The longest value is zero when the user has no posts.
    """
    result = {"sessions": 0, "total_minutes": 0, "kudos": 0, "longest": 0}
    for post in data["posts"]:
        if post["username"] == username:
            result["sessions"] += 1
            result["total_minutes"] += post["study_minutes"]
            result["kudos"] += post["kudos"]
            result["longest"] = max(result["longest"], post["study_minutes"])
    return result


def start_timer(now=None):
    """Start counting study time.

    Parameters
    ----------
    now : float, optional
        Clock value in seconds, useful for tests. Normally left out.

    Returns
    -------
    dict
        Timer with its mode, clock reading, study minutes, and breaks.
    """
    if now is None:
        now = monotonic()
    return {"mode": "study", "changed": now,
            "study_minutes": 0.0, "breaks": []}


def timer_values(timer, now=None):
    """Work out study and break minutes so far without changing them.

    Parameters
    ----------
    timer : dict
        Timer from start_timer.
    now : float, optional
        Clock value in seconds, useful for tests. Normally left out.

    Returns
    -------
    tuple
        Study minutes and a list of break lengths in minutes.
    """
    if now is None:
        now = monotonic()
    # Convert the seconds since the last change into minutes.
    elapsed = (now - timer["changed"]) / 60
    if elapsed < 0:
        raise ValueError("The clock cannot go backwards.")
    study = timer["study_minutes"]
    # Copy the breaks so this calculation leaves the timer unchanged.
    breaks = list(timer["breaks"])
    if timer["mode"] == "study":
        study += elapsed
    elif elapsed > 0:
        breaks.append(elapsed)
    return study, breaks


def switch_timer(timer, now=None):
    """Pause studying, or resume if already on a break.

    Parameters
    ----------
    timer : dict
        Timer dictionary to update.
    now : float, optional
        Clock value in seconds, useful for tests. Normally left out.

    Returns
    -------
    None
        Updates the times and mode in the same timer dictionary.
    """
    if now is None:
        now = monotonic()
    study, breaks = timer_values(timer, now)
    timer["study_minutes"] = study
    timer["breaks"] = breaks
    if timer["mode"] == "study":
        timer["mode"] = "break"
    else:
        timer["mode"] = "study"
    # Begin the next study or break period at this time.
    timer["changed"] = now
