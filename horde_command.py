"""Horde Command desktop GUI. Launch using: python horde_command.py"""
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from horde_core import (GuildMember, GuildRoster, DungeonGroup, HordeStorage,
                        RACES, CLASSES, ROLES)

DATA_PATH = Path(__file__).resolve().parent / 'horde_data.json'


class HordeCommandApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Horde Command | Guild Manager')
        self.geometry('960x650')
        self.minsize(780, 520)
        self.storage = HordeStorage(DATA_PATH)
        try:
            self.roster, self.groups = self.storage.load()
        except (OSError, ValueError, TypeError, KeyError) as exc:
            messagebox.showwarning('Data could not be loaded', f'{exc}\nStarting with an empty roster.')
            self.roster, self.groups = GuildRoster(), []
        self.configure(bg='#17171b')
        self._style()
        self._layout()
        self.refresh()

    def _style(self):
        s = ttk.Style(self)
        s.theme_use('clam')
        s.configure('TFrame', background='#202027')
        s.configure('TLabel', background='#202027', foreground='#ededed', font=('Segoe UI', 10))
        s.configure('Title.TLabel', font=('Segoe UI', 19, 'bold'), foreground='#f5d397')
        s.configure('TButton', font=('Segoe UI', 10), padding=(10, 7))
        s.configure('TNotebook', background='#17171b', borderwidth=0)
        s.configure('TNotebook.Tab', padding=(16, 9))
        s.configure('Treeview', background='#292932', foreground='#f3f3f3', fieldbackground='#292932', rowheight=28, font=('Segoe UI', 10))
        s.configure('Treeview.Heading', background='#591c25', foreground='white', font=('Segoe UI', 10, 'bold'))
        s.map('Treeview', background=[('selected', '#96323b')])

    def _layout(self):
        self.header = tk.Frame(self, bg='#591c25', height=78)
        self.header.pack(fill='x')
        tk.Label(self.header, text='HORDE COMMAND', font=('Segoe UI', 23, 'bold'), bg='#591c25', fg='#fff0d5').pack(anchor='w', padx=20, pady=(10, 0))
        tk.Label(self.header, text='Guild roster & dungeon party management', bg='#591c25', fg='#edc3b6').pack(anchor='w', padx=22)
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill='both', expand=True, padx=12, pady=12)
        self.roster_tab = ttk.Frame(self.tabs)
        self.party_tab = ttk.Frame(self.tabs)
        self.tabs.add(self.roster_tab, text='Guild Roster')
        self.tabs.add(self.party_tab, text='Dungeon Groups')
        self._roster_view()
        self._party_view()
        self.status = tk.StringVar(value='Ready')
        tk.Label(self, textvariable=self.status, anchor='w', bg='#17171b', fg='#d0bda4').pack(fill='x', padx=16, pady=(0, 8))

    def _roster_view(self):
        f = self.roster_tab
        top = ttk.Frame(f)
        top.pack(fill='x', padx=14, pady=12)
        ttk.Label(top, text='Character Roster', style='Title.TLabel').pack(side='left')
        ttk.Button(top, text='+ Add Character', command=self.add_character).pack(side='right')
        searchrow = ttk.Frame(f)
        searchrow.pack(fill='x', padx=14, pady=(0, 10))
        ttk.Label(searchrow, text='Search:').pack(side='left')
        self.search_var = tk.StringVar()
        self.search_var.trace_add('write', lambda *_: self.refresh_roster())
        ttk.Entry(searchrow, textvariable=self.search_var, width=30).pack(side='left', padx=8)
        ttk.Label(searchrow, text='Role:').pack(side='left', padx=(20, 5))
        self.role_filter = tk.StringVar(value='All')
        filter_box = ttk.Combobox(searchrow, textvariable=self.role_filter, values=['All', *ROLES], state='readonly', width=11)
        filter_box.pack(side='left')
        filter_box.bind('<<ComboboxSelected>>', lambda _: self.refresh_roster())
        outer = ttk.Frame(f)
        outer.pack(fill='both', expand=True, padx=14)
        columns = ('name', 'race', 'class', 'level', 'role')
        self.roster_tree = ttk.Treeview(outer, columns=columns, show='headings', selectmode='browse')
        for key, label, width in [('name','Character',180), ('race','Race',140), ('class','Class',150), ('level','Level',80), ('role','Dungeon Role',130)]:
            self.roster_tree.heading(key, text=label)
            self.roster_tree.column(key, width=width, minwidth=65, stretch=True)
        sb = ttk.Scrollbar(outer, command=self.roster_tree.yview)
        self.roster_tree.configure(yscrollcommand=sb.set)
        self.roster_tree.pack(side='left', fill='both', expand=True)
        sb.pack(side='left', fill='y')
        self.roster_tree.bind('<Double-1>', lambda _: self.edit_character())
        buttons = ttk.Frame(f)
        buttons.pack(fill='x', padx=14, pady=12)
        ttk.Button(buttons, text='Edit Selected', command=self.edit_character).pack(side='left', padx=(0, 8))
        ttk.Button(buttons, text='Remove Selected', command=self.remove_character).pack(side='left')
        self.roster_count = ttk.Label(buttons, text='')
        self.roster_count.pack(side='right')

    def _party_view(self):
        f = self.party_tab
        top = ttk.Frame(f)
        top.pack(fill='x', padx=14, pady=12)
        ttk.Label(top, text='Five-Character Dungeon Groups', style='Title.TLabel').pack(side='left')
        ttk.Button(top, text='+ Create Group', command=self.create_group).pack(side='right')
        ttk.Label(f, text='A balanced group contains 1 Tank, 1 Healer, and 3 Damage characters.').pack(anchor='w', padx=14, pady=(0, 12))
        self.groups_tree = ttk.Treeview(f, columns=('group', 'members', 'balance'), show='headings', selectmode='browse')
        for key, name, width in [('group','Group Name',200), ('members','Members',460), ('balance','Role Check',130)]:
            self.groups_tree.heading(key, text=name)
            self.groups_tree.column(key, width=width, minwidth=90)
        self.groups_tree.pack(fill='both', expand=True, padx=14)
        row = ttk.Frame(f)
        row.pack(fill='x', padx=14, pady=12)
        ttk.Button(row, text='Delete Selected Group', command=self.delete_group).pack(side='left')
        ttk.Button(row, text='Check Group Roles', command=self.inspect_group).pack(side='left', padx=8)

    def _selected_member(self):
        selection = self.roster_tree.selection()
        if not selection:
            messagebox.showinfo('Select a character', 'Select a character from the roster first.')
            return None
        return selection[0]

    def _member_dialog(self, existing=None):
        dialog = tk.Toplevel(self)
        dialog.title('Edit Character' if existing else 'Add Character')
        dialog.transient(self)
        dialog.grab_set()
        dialog.configure(bg='#202027')
        dialog.resizable(False, False)
        vars_ = {'name': tk.StringVar(value=existing.name if existing else ''),
                 'race': tk.StringVar(value=existing.race if existing else RACES[0]),
                 'character_class': tk.StringVar(value=existing.character_class if existing else CLASSES[0]),
                 'level': tk.StringVar(value=str(existing.level) if existing else '1'),
                 'role': tk.StringVar(value=existing.role if existing else 'Damage')}
        for i, (field, label, choices) in enumerate([
                ('name','Character Name',None), ('race','Race',RACES),
                ('character_class','Class',CLASSES), ('level','Level (1–80)',None),
                ('role','Dungeon Role',ROLES)]):
            tk.Label(dialog, text=label, bg='#202027', fg='#f2f2f2').grid(row=i, column=0, sticky='w', padx=16, pady=9)
            if choices:
                widget = ttk.Combobox(dialog, textvariable=vars_[field], values=choices, state='readonly', width=26)
            else:
                widget = ttk.Entry(dialog, textvariable=vars_[field], width=29)
            widget.grid(row=i, column=1, padx=16, pady=9)
            if field == 'name':
                widget.focus_set()
        result = []
        def save():
            try:
                member = GuildMember(name=vars_['name'].get(), race=vars_['race'].get(),
                                     character_class=vars_['character_class'].get(),
                                     level=vars_['level'].get(), role=vars_['role'].get())
                if existing:
                    self.roster.update_member(existing.id, member)
                else:
                    self.roster.add_member(member)
                self._persist()
            except (ValueError, OSError) as exc:
                messagebox.showerror('Cannot save character', str(exc), parent=dialog)
                return
            result.append(True)
            dialog.destroy()
        ttk.Button(dialog, text='Save Character', command=save).grid(row=5, column=0, columnspan=2, pady=16)
        dialog.bind('<Return>', lambda _: save())
        self.wait_window(dialog)
        return bool(result)

    def add_character(self):
        if self._member_dialog():
            self.refresh()
            self.status.set('Character added.')

    def edit_character(self):
        member_id = self._selected_member()
        if member_id and self._member_dialog(self.roster.get_member(member_id)):
            self.refresh()
            self.status.set('Character updated.')

    def remove_character(self):
        member_id = self._selected_member()
        if not member_id:
            return
        member = self.roster.get_member(member_id)
        if not messagebox.askyesno('Remove Character', f'Remove {member.name} from the guild roster?'):
            return
        self.roster.remove_member(member_id)
        self.groups = [g for g in self.groups if member_id not in g.member_ids]
        self._persist()
        self.refresh()
        self.status.set(f'Removed {member.name} and any affected groups.')

    def create_group(self):
        if len(self.roster.members) < 5:
            messagebox.showinfo('Not enough characters', 'Add at least five guild characters first.')
            return
        dialog = tk.Toplevel(self)
        dialog.title('Create Dungeon Group')
        dialog.transient(self)
        dialog.grab_set()
        dialog.configure(bg='#202027')
        ttk.Label(dialog, text='Group Name:').pack(anchor='w', padx=15, pady=(15, 3))
        group_name = tk.StringVar()
        ttk.Entry(dialog, textvariable=group_name, width=42).pack(padx=15)
        ttk.Label(dialog, text='Choose exactly five characters (Ctrl+click to select multiple).').pack(anchor='w', padx=15, pady=(15, 5))
        members = sorted(self.roster.members, key=lambda m: m.name.casefold())
        lb = tk.Listbox(dialog, selectmode='multiple', width=52, height=min(14, len(members)),
                        bg='#292932', fg='white', selectbackground='#96323b', exportselection=False)
        for m in members:
            lb.insert('end', f'{m.name} — {m.character_class} / {m.role} (Lv {m.level})')
        lb.pack(padx=15, pady=(0, 10))
        def save_group():
            ids = [members[i].id for i in lb.curselection()]
            try:
                group = DungeonGroup(group_name.get(), ids)
                if any(g.name.casefold() == group.name.casefold() for g in self.groups):
                    raise ValueError('A group with that name already exists.')
                self.groups.append(group)
                self._persist()
            except (ValueError, OSError) as exc:
                messagebox.showerror('Cannot create group', str(exc), parent=dialog)
                return
            dialog.destroy()
            self.refresh()
            self.status.set('Dungeon group created.')
            if not group.validate_roles(self.roster):
                messagebox.showwarning('Role Balance', 'Group saved, but it does not have 1 Tank, 1 Healer, and 3 Damage characters.')
        ttk.Button(dialog, text='Create Group', command=save_group).pack(pady=(0, 15))
        self.wait_window(dialog)

    def _selected_group(self):
        selected = self.groups_tree.selection()
        if not selected:
            messagebox.showinfo('Select a group', 'Select a group first.')
            return None
        return next((g for g in self.groups if g.id == selected[0]), None)

    def delete_group(self):
        group = self._selected_group()
        if group and messagebox.askyesno('Delete Group', f'Delete group {group.name}?'):
            self.groups.remove(group)
            self._persist()
            self.refresh()

    def inspect_group(self):
        group = self._selected_group()
        if group:
            members = [self.roster.get_member(mid) for mid in group.member_ids]
            counts = {r: sum(m.role == r for m in members) for r in ROLES}
            messagebox.showinfo(group.name, f"Tank: {counts['Tank']} / 1\nHealer: {counts['Healer']} / 1\nDamage: {counts['Damage']} / 3\n\n" +
                                ('Balanced group!' if group.validate_roles(self.roster) else 'Role composition needs adjustment.'))

    def _persist(self):
        self.storage.save(self.roster, self.groups)

    def refresh_roster(self):
        for row in self.roster_tree.get_children():
            self.roster_tree.delete(row)
        for member in self.roster.search_members(self.search_var.get(), self.role_filter.get()):
            self.roster_tree.insert('', 'end', iid=member.id,
                                    values=(member.name, member.race, member.character_class, member.level, member.role))
        self.roster_count.configure(text=f'{len(self.roster.members)} characters in roster')

    def refresh(self):
        self.refresh_roster()
        for row in self.groups_tree.get_children():
            self.groups_tree.delete(row)
        for group in self.groups:
            member_names = ', '.join(self.roster.get_member(mid).name for mid in group.member_ids)
            self.groups_tree.insert('', 'end', iid=group.id,
                                    values=(group.name, member_names, 'Balanced' if group.validate_roles(self.roster) else 'Needs roles'))


def main():
    app = HordeCommandApp()
    app.mainloop()


if __name__ == '__main__':
    main()
