# Horde Command

Horde Command is a Python desktop application for organizing World of Warcraft Horde guild characters and assembling five-character dungeon parties. It is an unofficial, independently operated project and is not affiliated with Blizzard Entertainment.

## Features

- Maintain a roster of characters with names, races, classes, levels, and dungeon roles.
- Add, edit, delete, search, and filter roster entries.
- Build five-character dungeon parties from the guild roster.
- Evaluate party composition against one Tank, one Healer, and three Damage roles.
- Preserve roster and party information using local JSON storage.
- Validate inputs and prevent duplicate character names.

## Requirements

- Python 3.10 or later
- Tkinter (included with standard Python installations on Windows)
- No third-party packages required

## Launching the application

From the project directory, run:

```bash
python horde_command.py
```

On Windows, the Python launcher can also be used:

```powershell
py horde_command.py
```

The `run_horde_command.bat` launcher is available for Windows.

## Using Horde Command

The **Guild Roster** tab maintains character records. The **Dungeon Groups** tab creates parties using existing guild characters and displays whether their roles form a balanced party.

Application data is saved to `horde_data.json` in the project directory. The file is created as characters and groups are saved, and is excluded from version control. No online connection or game account is required.

## Running tests

From the project directory:

```bash
python -m unittest discover -s tests -v
```

## Architecture

The application separates the interface from the underlying data model.

| Module | Main responsibilities |
|---|---|
| `horde_command.py` | Tkinter user interface and interactive application events |
| `horde_core.py` | Character records, roster operations, party validation, and JSON persistence |

The project uses five classes: `GuildMember`, `GuildRoster`, `DungeonGroup`, `HordeStorage`, and `HordeCommandApp`.

Additional design material and the implementation report are located in `docs/`. Automated tests are located in `tests/`.

## Limitations

Horde Command uses manually entered data and does not integrate with World of Warcraft servers or Blizzard APIs. Dungeon groups are limited to five distinct characters. The level range is currently 1–80.
