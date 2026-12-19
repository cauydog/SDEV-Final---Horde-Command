# Horde Command — Implementation and Testing Report

**Project:** SDEV220 individual Python final project  
**Business context:** Blizzard Entertainment's World of Warcraft community (unofficial prototype)

## Implementation summary
Horde Command is a desktop guild roster and five-character dungeon party manager. It provides a graphical interface with Roster and Dungeon Groups tabs, modal forms, a searchable/sortable character listing, group balance checks, and automatic JSON persistence.

## Requirements evaluation

| Requirement | Implementation |
|---|---|
| Graphical, user-friendly interface | Tkinter forms, comboboxes, tables, buttons, confirmation dialogs |
| Minimum three classes | `GuildMember`, `GuildRoster`, `DungeonGroup`, `HordeStorage`, `HordeCommandApp` |
| Collections | Lists for members/groups and dictionaries for role counts and JSON |
| Persistent results | Save/load with a locally generated `horde_data.json` |
| Error-free program | Python source compiled; five core tests pass in development environment |
| Documentation | Proposal, UML diagram, README, tests, and this report |

## Test results

Core logic was executed with:

```
python -m unittest discover -s tests -v
```

Expected and observed results during development:

```
test_add_search_and_duplicate ... ok
test_invalid_group_size ... ok
test_invalid_values ... ok
test_party_roles_and_persistence ... ok
test_update_delete ... ok

Ran 5 tests
OK
```

### Sample program output / behavior

With five example characters:

| Character | Role | Level |
|---|---|---:|
| Gromak | Tank | 60 |
| Morveth | Healer | 60 |
| Tharuk | Damage | 60 |
| Zarvek | Damage | 60 |
| Ulgor | Damage | 60 |

Creating the dungeon group **Scarlet Monastery** produces **Balanced**, since the roster has exactly 1 Tank, 1 Healer and 3 Damage roles. Duplicate character names and invalid levels produce validation errors. Removing a character also removes groups containing that character.

## Important testing limitation
Python compilation and all five core tests passed. A virtual-display GUI smoke test also passed: the application window instantiated, displayed five roster rows and a Balanced dungeon group, and reloaded saved JSON successfully. The application has not been verified through a full manual interaction session on Windows. The table above illustrates expected GUI behavior and is not a screenshot of a completed Windows GUI run.

## Manual acceptance test procedure (Windows)

1. Start `py horde_command.py`, confirm a window opens.
2. Add a character, edit it, filter by role, and search by name.
3. Add five characters (one Tank, one Healer, three Damage), create a group, verify the label shows Balanced.
4. Close the app and reopen it to confirm data persists.
5. Remove one character and verify affected group disappears.

## Future improvements that I would like to add
Custom role presets, groups with more than five members, sharing guild data across computers, and raid activity scheduling could be considered in future releases but are deliberately outside the final-project scope.
