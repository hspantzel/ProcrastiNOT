PROCRASTINOT

Run all cells of ProcrastiNOT.ipynb. The 2 .py files and logo.png should be
in the same directory. Install any missing packages with
    %pip install -r requirements.txt
in a new cell, then restart the kernel and run all cells.

Once running:
Enter a name and press "Use username". Pressing Start will begin timing you.
Break will pause study time and start counting a break; Resume will continue
study time; Finish will fill in the study and break durations. Enter details
of your work and press Post session. Alternatively, all durations can be
entered manually. Enter the length of any breaks in minutes, comma-separated
(for example 5, 3), or leave blank.

All users in this notebook share one common set of posts. You may wish to
change name from time to time and "act as" someone else. Pressing the kudos
button increments the count by 1. There is no way to decrease kudos, nor to
award yourself kudos. The only personal record is the longest active study
time in a single session, with breaks excluded. Each user also has totals
for time studied, number of sessions and kudos.

All current users, posts and kudos are written to study_data.json when you
choose a username, post a session or give kudos. Leave the notebook and
machine running while making measurements. Any timing in progress will be
lost if you restart the kernel, so be sure to press Finish and Post session.
There should only be one set of widgets active. Rerun the app cell to reload
the saved data and update the display. As it stands, this is a simulation
on one machine, using usernames without passwords, with no monitoring of
other tabs and no camera.

ProcrastiNOT.ipynb: description and app plus some examples
study_tracker.py: most of the functions to do with posts, times, records, I/O
notebook_ui.py: defines the buttons and general appearance
logo.png: the app logo
tests/: various unit tests on functions and buttons
requirements.txt: packages to run the app and tests

To run all tests:
    python -m pytest -q
from the directory containing the files. Tests that save data use temporary
files, and the notebook examples use separate sample data. None of these
alter the existing saved data. The main extra topics are ipywidgets and
associated callbacks, writing to and reading from JSON files, and measuring
elapsed time. There are also a few routines to locate files and display text.

Links to relevant pages are given in the notebook.
