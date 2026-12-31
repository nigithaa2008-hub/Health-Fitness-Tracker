# Health & Fitness Tracker

A menu-driven Python app to record daily health and fitness data.

## Features
- Log workouts, steps, water, sleep and weight, with an optional note
- Today's summary
- 7-day report with text bar charts and averages
- View and delete recent entries
- Input checks for range and date
- Data saved locally in SQLite

## Requirements
Python 3.8 or newer. No packages to install.

## Run
    python fitness.py

On macOS or Linux, use `python3` if `python` is not found.
Data is saved in `fitness.db` in the folder you run it from.

## Test
    python -m unittest -v

## Files
| File | Purpose |
|---|---|
| fitness.py | Application: storage, reports and menu |
| test_fitness.py | Tests |
| README.md | Project guide |

## Limits
Single user, no login, no graphical interface.
