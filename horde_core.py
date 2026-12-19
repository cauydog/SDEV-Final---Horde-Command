"""Horde Command data model and application rules (no external dependencies)."""
from __future__ import annotations
from dataclasses import dataclass, asdict
import json
from pathlib import Path
from uuid import uuid4

RACES = ('Orc', 'Undead', 'Tauren', 'Troll', 'Blood Elf', 'Goblin', 'Other')
CLASSES = ('Warrior', 'Paladin', 'Hunter', 'Rogue', 'Priest', 'Shaman', 'Mage', 'Warlock', 'Druid', 'Death Knight', 'Monk', 'Other')
ROLES = ('Tank', 'Healer', 'Damage')


@dataclass
class GuildMember:
    name: str
    race: str
    character_class: str
    level: int
    role: str
    id: str = ''

    def __post_init__(self):
        self.name = str(self.name).strip()
        if not self.name:
            raise ValueError('Character name is required.')
        if self.race not in RACES:
            raise ValueError('Choose a valid race.')
        if self.character_class not in CLASSES:
            raise ValueError('Choose a valid class.')
        try:
            self.level = int(self.level)
        except (TypeError, ValueError):
            raise ValueError('Level must be a whole number.') from None
        if not 1 <= self.level <= 80:
            raise ValueError('Level must be between 1 and 80.')
        if self.role not in ROLES:
            raise ValueError('Choose a valid dungeon role.')
        if not self.id:
            self.id = uuid4().hex


class GuildRoster:
    def __init__(self, members=None):
        self.members: list[GuildMember] = list(members or [])

    def add_member(self, member: GuildMember):
        if any(m.name.casefold() == member.name.casefold() for m in self.members):
            raise ValueError('A character with that name already exists.')
        self.members.append(member)

    def get_member(self, member_id):
        for member in self.members:
            if member.id == member_id:
                return member
        raise ValueError('Character not found.')

    def update_member(self, member_id, replacement: GuildMember):
        old = self.get_member(member_id)
        if any(m.id != member_id and m.name.casefold() == replacement.name.casefold() for m in self.members):
            raise ValueError('A character with that name already exists.')
        replacement.id = old.id
        self.members[self.members.index(old)] = replacement

    def remove_member(self, member_id):
        member = self.get_member(member_id)
        self.members.remove(member)

    def search_members(self, query='', role='All'):
        q = query.strip().casefold()
        return sorted((m for m in self.members if (role == 'All' or m.role == role) and
                       (not q or q in ' '.join([m.name, m.race, m.character_class]).casefold())),
                      key=lambda m: m.name.casefold())


@dataclass
class DungeonGroup:
    name: str
    member_ids: list[str]
    id: str = ''

    def __post_init__(self):
        self.name = self.name.strip()
        if not self.name:
            raise ValueError('A group name is required.')
        if len(self.member_ids) != 5 or len(set(self.member_ids)) != 5:
            raise ValueError('A dungeon group must contain five different characters.')
        if not self.id:
            self.id = uuid4().hex

    def validate_roles(self, roster: GuildRoster):
        members = [roster.get_member(member_id) for member_id in self.member_ids]
        counts = {role: sum(m.role == role for m in members) for role in ROLES}
        return counts == {'Tank': 1, 'Healer': 1, 'Damage': 3}


class HordeStorage:
    def __init__(self, path):
        self.path = Path(path)

    def load(self):
        if not self.path.exists():
            return GuildRoster(), []
        data = json.loads(self.path.read_text(encoding='utf-8'))
        roster = GuildRoster()
        for item in data.get('members', []):
            roster.add_member(GuildMember(**item))
        groups = []
        for item in data.get('groups', []):
            try:
                group = DungeonGroup(**item)
                [roster.get_member(mid) for mid in group.member_ids]
                groups.append(group)
            except ValueError:
                continue  # skip groups referring to characters removed outside the app
        return roster, groups

    def save(self, roster: GuildRoster, groups: list[DungeonGroup]):
        data = {'version': 1, 'members': [asdict(m) for m in roster.members],
                'groups': [asdict(g) for g in groups]}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(self.path.suffix + '.tmp')
        temporary.write_text(json.dumps(data, indent=2), encoding='utf-8')
        temporary.replace(self.path)
