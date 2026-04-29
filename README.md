# ZenStation v1

AI-Powered Media & Task Station in a cyberpunk/minimal style.

ZenStation is a desktop pet project that combines three daily productivity essentials:
- a local music player,
- a task manager with persistent storage,
- a Pomodoro timer for focus sessions.

Built with Python and a modern dark UI using CustomTkinter.

## Tech Stack

- Python 3.12
- CustomTkinter (GUI)
- Pygame CE (audio engine, imported as `pygame`)
- SQLite (task storage)
- PyInstaller (single-file `.exe` build)

## Features

### Media Player
- Select any folder with local audio tracks
- Supported formats: `.mp3`, `.wav`, `.ogg`, `.flac`
- Play / Pause / Previous / Next controls
- Live progress bar and time display
- Volume slider
- Auto-play next track

### Task Manager
- Add tasks quickly (Enter or button)
- Mark tasks as done with checkboxes
- Delete tasks
- Persistent SQLite storage (`zenstation.db`)

### Pomodoro Core
- Focus and Break modes
- Start / Resume / Pause / Reset / Skip controls
- Live timer and progress visualization

## Project Structure

```text
.
├── app.py           # Main GUI and feature logic
├── storage.py       # SQLite task storage layer
├── requirements.txt # Python dependencies
└── setup_exe.py     # One-file exe build script
```

## Quick Start

### 1) Create virtual environment

```powershell
python -m venv .venv
.venv\Scripts\activate
```

### 2) Install dependencies

```powershell
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

### 3) Run app

```powershell
python app.py
```

## Build `.exe` (Windows)

```powershell
python setup_exe.py
```

Output:

```text
dist/ZenStation_v1.exe
```

## Troubleshooting

If `pygame` fails to build from source on Python 3.12, force binary install:

```powershell
pip install --only-binary=:all: pygame-ce
```

## Design Notes

- Dark theme
- Rounded cards and controls
- Unicode icons/symbols for controls
- Roboto font preference with system sans-serif fallback

## Roadmap (v1.x)

- Save last opened music folder
- Clickable playlist items
- App icon + splash screen for release build
- Settings panel (Pomodoro durations, theme accents)

## License

This project is released as a personal pet project.  
You can add your preferred license (MIT recommended) before public release.
