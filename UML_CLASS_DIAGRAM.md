# Horde Command — UML-style Class Diagram

```mermaid
classDiagram
    class GuildMember {
      +str id
      +str name
      +str race
      +str character_class
      +int level
      +str role
      +__post_init__()
    }
    class GuildRoster {
      +list~GuildMember~ members
      +add_member(member)
      +get_member(member_id)
      +update_member(member_id, replacement)
      +remove_member(member_id)
      +search_members(query, role)
    }
    class DungeonGroup {
      +str id
      +str name
      +list~str~ member_ids
      +validate_roles(roster) bool
    }
    class HordeStorage {
      +Path path
      +load()
      +save(roster, groups)
    }
    class HordeCommandApp {
      +GuildRoster roster
      +list~DungeonGroup~ groups
      +add_character()
      +edit_character()
      +remove_character()
      +create_group()
      +refresh()
    }
    GuildRoster "1" o-- "0..*" GuildMember : stores
    DungeonGroup "1" --> "5" GuildMember : references by ID
    HordeCommandApp --> GuildRoster
    HordeCommandApp --> DungeonGroup
    HordeCommandApp --> HordeStorage
    HordeStorage --> GuildRoster
    HordeCommandApp --|> Tk : inherits
```

