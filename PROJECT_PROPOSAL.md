# Horde Command — System Proposal

**Course:** SDEV220  **Corporation context:** Blizzard Entertainment (World of Warcraft)

## Purpose
Horde Command is an unofficial educational prototype for World of Warcraft's player community. It helps a Horde guild organizer record character details and assemble five-character dungeon parties without using a spreadsheet.

## Scope
In scope: a graphical desktop application, add/edit/remove/search roster entries, role and level validation, creation and deletion of five-person parties, composition checking (one Tank, one Healer, three Damage), local JSON persistence.

Out of scope: online Blizzard API integration, authentication, live character synchronization, game modifications, shared cloud database and raid matchmaking. These boundaries keep the project feasible for one person.

## Architecture
Python 3 + Tkinter event-driven interface; `GuildMember`, `GuildRoster`, `DungeonGroup`, `HordeStorage`, and `HordeCommandApp` classes; lists of members/groups and dictionaries for serialized JSON and role counts.

## Development approach
Project tasks are tracked using a Kanban board. The application separates core data operations from the graphical interface, with automated unit tests covering roster validation, party composition, and file storage.

**Project board:** https://trello.com/b/iNVpmF0q/horde-command-sdev220-final-project

This is a class project, not an official Blizzard tool.
