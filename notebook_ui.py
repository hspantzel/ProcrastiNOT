"""Buttons and the study feed for ProcrastiNOT."""

from html import escape
from pathlib import Path

import ipywidgets as w

from study_tracker import (
    add_post, add_user, give_kudos, load_data, personal_records, save_data,
    start_timer, switch_timer, timer_values,
)


def create_app(save_path=None):
    """Make the buttons, form, and shared feed.

    Parameters
    ----------
    save_path : str or pathlib.Path, optional
        Save file. Uses study_data.json in this folder by default.

    Returns
    -------
    ipywidgets.VBox
        Page of widgets to display in the notebook.
    """
    if save_path is None:
        save_path = Path(__file__).with_name("study_data.json")
    data = load_data(save_path)
    state = {"username": None, "timer": None}
    style = {"description_width": "initial"}
    name = w.Text(description="Username:")
    join = w.Button(description="Use username")
    profile = w.Label(value="Choose a username to begin.")
    course = w.Text(description="Course:", placeholder="COGS 18")
    activity = w.Dropdown(description="Activity:", options=[
        "Homework", "Midterm prep", "Finals prep", "Other study"])
    minutes = w.FloatText(description="Study minutes:", style=style)
    breaks = w.Text(description="Break minutes:", placeholder="e.g. 5, 3",
                    style=style)
    assignments = w.IntText(description="Assignments:", style=style)
    caption = w.Textarea(description="What you did:", style=style)
    start = w.Button(description="Start", button_style="success")
    pause = w.Button(description="Break")
    finish = w.Button(description="Finish")
    post_button = w.Button(description="Post session")
    timer_text = w.Label(value="Timer ready.")
    message = w.Label()
    records = w.HTML()
    feed = w.VBox()

    def refresh():
        """Show the latest posts, totals, and timer status.

        Returns
        -------
        None
            Updates what is shown on the page.
        """
        active = state["timer"] is not None
        for control in [name, join, minutes, breaks]:
            control.disabled = active
        start.disabled = active or state["username"] is None
        pause.disabled = not active
        finish.disabled = not active
        post_button.disabled = active or state["username"] is None
        pause.description = "Break"
        timer_text.value = "Timer ready. Totals appear when you finish."
        if active:
            timer_text.value = "Studying."
            if state["timer"]["mode"] == "break":
                timer_text.value = "On a break."
                pause.description = "Resume"
        if state["username"] is None:
            profile.value = "Using: no username yet"
        else:
            profile.value = "Using: " + state["username"]
        result = personal_records(data, state["username"])
        records.value = (
            f"<b>Longest active study session: {result['longest']:.2f} min</b>"
            f"<br>{result['sessions']} sessions · "
            f"{result['total_minutes']:.2f} total study min · "
            f"{result['kudos']} kudos received"
        )
        cards = []
        # Reverse a copy so the saved post order stays the same.
        posts = data["posts"].copy()
        posts.reverse()
        for post in posts:
            # Keep user text from being treated as HTML.
            info = w.HTML(
                f"<b>{escape(post['username'])}</b> · "
                f"{escape(post['course'])} · {escape(post['activity'])}<br>"
                f"{post['study_minutes']:.2f} study min · "
                f"{sum(post['breaks']):.2f} break min · "
                f"{post['assignments']} assignments<br>"
                f"{escape(post['caption'])}<br>{post['kudos']} kudos"
            )
            kudos = w.Button(description="Give kudos")
            # Link this button to the post it belongs to.
            kudos.post_id = post["id"]
            kudos.disabled = state["username"] in [None, post["username"]]
            kudos.on_click(handle_click)
            cards.append(w.VBox([info, kudos]))
        if len(cards) == 0:
            cards.append(w.Label(value="No sessions posted yet."))
        feed.children = cards

    def handle_click(button):
        """Check which button was clicked and run its action.

        Parameters
        ----------
        button : ipywidgets.Button
            Button that was clicked. Kudos buttons also store a post_id.

        Returns
        -------
        None
            Runs the action and shows the result, or an error message.
        """
        if button.disabled:
            return
        try:
            message.value = ""
            if button is join:
                state["username"] = add_user(data, name.value)
                save_data(data, save_path)
            elif button is start:
                state["timer"] = start_timer()
            elif button is pause:
                switch_timer(state["timer"])
            elif button is finish:
                # Finish fills in the times; posting is a separate step.
                minutes.value, durations = timer_values(state["timer"])
                break_text = []
                for duration in durations:
                    break_text.append(str(duration))
                breaks.value = ", ".join(break_text)
                state["timer"] = None
                message.value = "Finished. Review the details, then post."
            elif button is post_button:
                # Turn comma-separated break times into numbers.
                durations = []
                if breaks.value.strip():
                    for value in breaks.value.split(","):
                        durations.append(float(value))
                add_post(data, state["username"], course.value,
                         activity.value, minutes.value, durations,
                         assignments.value, caption.value)
                save_data(data, save_path)
                minutes.value = 0
                breaks.value = ""
                assignments.value = 0
                caption.value = ""
                message.value = "Session posted and saved."
            else:
                give_kudos(data, state["username"], button.post_id)
                save_data(data, save_path)
                message.value = "Kudos added!"
            refresh()
        except (ValueError, OSError) as error:
            message.value = str(error)

    for button in [join, start, pause, finish, post_button]:
        button.on_click(handle_click)
    logo = w.Image(value=Path(__file__).with_name("logo.png").read_bytes(),
                   format="png", width=360)
    refresh()
    return w.VBox([
        logo,
        w.HTML("<p>Study, take breaks, and cheer each other on.</p>"),
        w.HBox([name, join]), profile,
        w.HBox([start, pause, finish]), timer_text,
        w.HTML("<p>Finish fills in the times below. You can also enter "
               "minutes manually. Separate break lengths with commas.</p>"),
        course, activity, minutes, breaks, assignments, caption,
        post_button, message, records,
        w.HTML("<h3>Everyone's posts</h3>"), feed,
    ], layout=w.Layout(max_width="700px"))
