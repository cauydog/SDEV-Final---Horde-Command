import json
import tempfile
import unittest
from pathlib import Path
from horde_core import GuildMember, GuildRoster, DungeonGroup, HordeStorage


def member(name, role='Damage'):
    return GuildMember(name, 'Orc', 'Warrior', 60, role)


class HordeCoreTests(unittest.TestCase):
    def setUp(self):
        self.roster = GuildRoster()

    def test_add_search_and_duplicate(self):
        self.roster.add_member(member('Garrosh'))
        self.assertEqual(self.roster.search_members('garr')[0].name, 'Garrosh')
        with self.assertRaises(ValueError):
            self.roster.add_member(member('garrosh'))

    def test_update_delete(self):
        original = member('Oldname')
        self.roster.add_member(original)
        self.roster.update_member(original.id, member('Newname'))
        self.assertEqual(self.roster.get_member(original.id).name, 'Newname')
        self.roster.remove_member(original.id)
        self.assertEqual(len(self.roster.members), 0)

    def test_invalid_values(self):
        for kwargs in [dict(name=' '), dict(level=81), dict(level='bad'), dict(role='DPS')]:
            values = dict(name='test', race='Orc', character_class='Warrior', level=1, role='Damage')
            values.update(kwargs)
            with self.assertRaises(ValueError):
                GuildMember(**values)

    def test_party_roles_and_persistence(self):
        members = [member('Tank','Tank'), member('Heals','Healer'), *[member(f'Dps{i}') for i in range(3)]]
        for m in members:
            self.roster.add_member(m)
        group = DungeonGroup('Scarlet Monastery', [m.id for m in members])
        self.assertTrue(group.validate_roles(self.roster))
        with tempfile.TemporaryDirectory() as directory:
            store = HordeStorage(Path(directory) / 'roster.json')
            store.save(self.roster, [group])
            loaded_roster, groups = store.load()
            self.assertEqual(len(loaded_roster.members), 5)
            self.assertEqual(groups[0].name, 'Scarlet Monastery')
            self.assertTrue(groups[0].validate_roles(loaded_roster))

    def test_invalid_group_size(self):
        with self.assertRaises(ValueError):
            DungeonGroup('Bad', ['a', 'b'])

if __name__ == '__main__':
    unittest.main()
