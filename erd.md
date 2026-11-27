# Narnia ERD

Third normal form schema for the Chronicles of Narnia. Twenty-one tables. Crow's foot: `||` exactly one, `|o` zero or one, `o{` zero or more.

```mermaid
erDiagram
    authors ||--o{ books : writes
    books ||--o{ chapters : contains
    books ||--o{ character_books : features
    books ||--o{ faction_memberships : scopes
    books ||--o{ artifact_custody : during

    character_types ||--o{ characters : classifies
    characters ||--o{ character_aliases : "also called"
    characters ||--o{ character_epithets : epithet
    characters ||--o{ character_books : appears_in
    characters ||--o{ character_events : takes_part
    characters ||--o{ faction_memberships : joins
    characters ||--o{ character_relationships : source
    characters ||--o{ character_relationships : target
    characters ||--o{ artifact_custody : bears
    places |o--o{ characters : "is origin of"

    character_books ||--o{ character_book_roles : "has role"
    roles ||--o{ character_book_roles : defines
    realms ||--o{ places : contains
    realms |o--o{ factions : "based in"
    places ||--o{ events : "happens at"
    chapters ||--o{ events : "told in"

    events ||--o{ character_events : includes
    factions ||--o{ faction_memberships : has
    relationship_types ||--o{ character_relationships : categorizes
    artifact_types ||--o{ artifacts : classifies
    artifacts ||--o{ artifact_custody : "held in"

    authors {
        int author_id PK
        string name UK
        int birth_year
        int death_year
    }

    books {
        int book_id PK
        int author_id FK
        string title UK
        int publication_year
        int publication_order UK
        int chronicle_order UK
    }

    chapters {
        int chapter_id PK
        int book_id FK
        int chapter_number
        string title
    }

    character_types {
        int character_type_id PK
        string name UK
        string description
    }

    characters {
        int character_id PK
        string primary_name
        int character_type_id FK
        int home_place_id FK
    }

    character_aliases {
        int character_alias_id PK
        int character_id FK
        string alias
    }

    character_epithets {
        int character_id PK
        string epithet PK
    }

    roles {
        int role_id PK
        string name UK
        string description
    }

    character_books {
        int character_id PK
        int book_id PK
    }

    character_book_roles {
        int character_id PK
        int book_id PK
        int role_id PK
    }

    realms {
        int realm_id PK
        string name UK
        string description
    }

    places {
        int place_id PK
        int realm_id FK
        string name
        string description
    }

    events {
        int event_id PK
        int chapter_id FK
        int place_id FK
        string name
        string description
    }

    character_events {
        int character_id PK
        int event_id PK
    }

    factions {
        int faction_id PK
        int realm_id FK
        string name UK
        string description
    }

    faction_memberships {
        int character_id PK
        int faction_id PK
        int book_id PK
    }

    relationship_types {
        int relationship_type_id PK
        string name UK
        string description
    }

    character_relationships {
        int character_id PK
        int related_character_id PK
        int relationship_type_id PK
    }

    artifact_types {
        int artifact_type_id PK
        string name UK
        string description
    }

    artifacts {
        int artifact_id PK
        int artifact_type_id FK
        string name UK
        string description
    }

    artifact_custody {
        int artifact_id PK
        int book_id PK
        int character_id PK
    }
```

`chapters` is unique on `(book_id, chapter_number)`. `places` is unique on `(realm_id, name)`. `character_aliases` is unique on `(character_id, alias)`. `home_place_id` may be empty. `factions.realm_id` may be empty when a faction is not tied to one realm. `character_relationships.character_id` and `related_character_id` are different characters. `(character_id, book_id)` in `character_book_roles` references `character_books`.

## Tables

| Table | What one row is |
| --- | --- |
| authors | A writer. Author birth and death stay here. |
| books | One of the chronicles. Publication order and chronicle order are both facts about that book. |
| chapters | A chapter of one book. |
| character_types | A kind of being: Human, Faun, Dog, Lion, Dwarf, Centaur, Giant, Marsh-wiggle, Mouse, Beaver, Horse, Badger, Wolf, Ape, Donkey, Unicorn, Star, Owl, Dryad, Witch, Dragon. |
| characters | One being, with one type and at most one place of origin. |
| character_aliases | Another name for that being, such as Cor for Shasta or White Witch for Jadis. |
| character_epithets | One epithet of a character, such as the Valiant or the Magnificent. |
| roles | A part played in a book, such as protagonist, antagonist, ally, mentor, or companion. |
| character_books | The link from a character to a book they appear in. |
| character_book_roles | One role a character plays in one book. |
| realms | A world or country, such as Narnia, Archenland, Calormen, England, or Charn. |
| places | A location inside one realm, such as Cair Paravel or Lantern Waste. |
| events | Something that happens in one chapter at one place. |
| character_events | A character taking part in an event. |
| factions | A side or company, such as the Old Narnians, the Telmarines, or the White Witch's court. |
| faction_memberships | A character belonging to a faction during one book. Membership can change from book to book. |
| relationship_types | A kind of tie, such as sibling, parent, spouse, mentor, or enemy. |
| character_relationships | A directed tie from one character to another. |
| artifact_types | A kind of object, such as weapon, vessel, magical object, or relic. |
| artifacts | An object, such as Lucy's cordial, Susan's horn, or the Dawn Treader. |
| artifact_custody | One character bearing one artifact during one book. |

## Third normal form

A column that is not part of any candidate key depends on the whole key, and on no other non-key column. Where a fact can occur more than once, it is part of a key or it is its own row.

**All-key tables.** These rows have no non-key columns:

- `character_books` is `(character_id, book_id)`.
- `character_book_roles` is `(character_id, book_id, role_id)`. Several roles in one book are several rows, so role is part of the key.
- `character_epithets` is `(character_id, epithet)`. Several epithets are several rows.
- `character_events` is `(character_id, event_id)`.
- `faction_memberships` is `(character_id, faction_id, book_id)`.
- `character_relationships` is `(character_id, related_character_id, relationship_type_id)`.
- `artifact_custody` is `(artifact_id, book_id, character_id)`. Several bearers in one book are several rows, so the bearer is part of the key.

**Single-column keys.**

- `authors`: `author_id` determines name, birth year, and death year. Name is a candidate key.
- `books`: `book_id` determines the author, title, publication year, publication order, and chronicle order. Title, publication order, and chronicle order are each candidate keys.
- `character_types`, `roles`, `realms`, `relationship_types`, and `artifact_types`: the id determines the name and the description. The name is a candidate key.
- `characters`: `character_id` determines the primary name, the one character type, and the place of origin.
- `factions`: `faction_id` determines the name, the description, and the home realm. The name is a candidate key.
- `events`: `event_id` determines the name, the description, the one chapter, and the one place.
- `artifacts`: `artifact_id` determines the name, the description, and the artifact type. The name is a candidate key.
- `character_aliases`: `character_alias_id` and `(character_id, alias)` are both candidate keys.

**Composite candidate keys.**

- `chapters`: `(book_id, chapter_number)` determines the title. The title depends on that pair.
- `places`: `(realm_id, name)` determines the description. The description depends on that pair.

Names and descriptions of types, roles, realms, relationships, and artifact types stay on those tables. `characters` stores `character_type_id` and `home_place_id`. `books` stores `author_id`. `events` stores `chapter_id`, and the book is a column on `chapters`. `places` stores `realm_id`.
