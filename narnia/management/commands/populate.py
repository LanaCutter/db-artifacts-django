"""Load the Chronicles of Narnia.

authors has one row because C. S. Lewis wrote every chronicle.
"""

from django.core.management.base import BaseCommand
from django.db import transaction

from narnia.models import (
    Artifact,
    ArtifactCustody,
    ArtifactType,
    Author,
    Book,
    Chapter,
    Character,
    CharacterAlias,
    CharacterBook,
    CharacterBookRole,
    CharacterEpithet,
    CharacterEvent,
    CharacterRelationship,
    CharacterType,
    Event,
    Faction,
    FactionMembership,
    Place,
    Realm,
    RelationshipType,
    Role,
)

# title, publication year, publication order, chronicle order
BOOKS = [
    ("lww", "The Lion, the Witch and the Wardrobe", 1950, 1, 2),
    ("pc", "Prince Caspian", 1951, 2, 4),
    ("vdt", "The Voyage of the Dawn Treader", 1952, 3, 5),
    ("sc", "The Silver Chair", 1953, 4, 6),
    ("hhb", "The Horse and His Boy", 1954, 5, 3),
    ("mn", "The Magician's Nephew", 1955, 6, 1),
    ("lb", "The Last Battle", 1956, 7, 7),
]

LWW_CHAPTERS = [
    (1, "Lucy Looks into a Wardrobe"),
    (2, "What Lucy Found There"),
    (3, "Edmund and the Wardrobe"),
    (4, "Turkish Delight"),
    (5, "Back on This Side of the Door"),
    (6, "Into the Forest"),
    (7, "A Day with the Beavers"),
    (8, "What Happened after Dinner"),
    (9, "In the Witch's House"),
    (10, "The Spell Begins to Break"),
    (11, "Aslan Is Nearer"),
    (12, "Peter's First Battle"),
    (13, "Deep Magic from the Dawn of Time"),
    (14, "The Triumph of the Witch"),
    (15, "Deeper Magic from before the Dawn of Time"),
    (16, "What Happened about the Statues"),
    (17, "The Hunting of the White Stag"),
]

MN_CHAPTERS = [
    (1, "The Wrong Door"),
    (2, "Digory and His Uncle"),
    (3, "The Wood Between the Worlds"),
    (4, "The Bell and the Hammer"),
    (5, "The Deplorable Word"),
    (6, "The Beginning of Uncle Andrew's Troubles"),
    (7, "What Happened at the Front Door"),
    (8, "The Fight at the Lamp-Post"),
    (9, "The Founding of Narnia"),
    (10, "The First Joke and Other Matters"),
    (11, "Digory and His Uncle Are Both in Trouble"),
    (12, "Strawberry's Adventure"),
    (13, "An Unexpected Meeting"),
    (14, "The Planting of the Tree"),
    (15, "The End of This Story and the Beginning of All the Others"),
]

REALMS = [
    ("england", "England", "The human world where the children live."),
    ("narnia", "Narnia", "The country Aslan sings into being."),
    ("calormen", "Calormen", "The southern empire whose capital is Tashbaan."),
    ("archenland", "Archenland", "The mountain kingdom south of Narnia."),
    ("charn", "Charn", "The dead world Jadis destroyed with the Deplorable Word."),
    ("aslans_country", "Aslan's Country", "The country beyond the end of the world."),
]

PLACES = [
    ("london", "London", "england", "The city the English children come from."),
    ("professors_house", "The Professor's House", "england", "The country house that holds the wardrobe."),
    ("cair_paravel", "Cair Paravel", "narnia", "The royal castle of Narnia on the eastern sea."),
    ("lantern_waste", "Lantern Waste", "narnia", "The woods where the lamp-post stands."),
    ("beavers_dam", "Beavers' Dam", "narnia", "The beavers' house on the river."),
    ("stone_table", "The Stone Table", "narnia", "The ancient table on the hill."),
    ("tumnus_cave", "Tumnus's Cave", "narnia", "The faun's cave near Lantern Waste."),
    ("miraz_castle", "Miraz's Castle", "narnia", "The Telmarine castle where Caspian is raised."),
    ("marshes", "Northern Marshes", "narnia", "The marsh country where Puddleglum lives."),
    ("western_garden", "The Western Garden", "narnia", "The walled garden at the western end of the world."),
    ("tashbaan", "Tashbaan", "calormen", "The capital city of Calormen."),
    ("anvard", "Anvard", "archenland", "The castle of the king of Archenland."),
    ("charn_palace", "The Royal Palace of Charn", "charn", "The hall of images where the bell hangs."),
    ("aslans_country", "Aslan's Country", "aslans_country", "The high country beyond the sea and the world."),
]

CHARACTER_TYPES = [
    ("human", "Human", "A son or daughter of Adam, or another human person."),
    ("faun", "Faun", "A person with a human body and the legs of a goat."),
    ("lion", "Lion", "A great cat. Aslan is the great Lion."),
    ("beaver", "Beaver", "A talking beaver of Narnia."),
    ("witch", "Witch", "A wielder of deep magic, such as Jadis."),
    ("dwarf", "Dwarf", "One of the dwarfs of Narnia."),
    ("mouse", "Mouse", "A talking mouse."),
    ("horse", "Horse", "A talking horse."),
    ("marsh_wiggle", "Marsh-wiggle", "A long-limbed person of the northern marshes."),
]

# key, primary name, type, home place or None
CHARACTERS = [
    ("lucy", "Lucy Pevensie", "human", "london"),
    ("edmund", "Edmund Pevensie", "human", "london"),
    ("peter", "Peter Pevensie", "human", "london"),
    ("susan", "Susan Pevensie", "human", "london"),
    ("aslan", "Aslan", "lion", "aslans_country"),
    ("tumnus", "Tumnus", "faun", "tumnus_cave"),
    ("jadis", "Jadis", "witch", "charn_palace"),
    ("beaver", "Mr. Beaver", "beaver", "beavers_dam"),
    ("caspian", "Caspian", "human", "miraz_castle"),
    ("trumpkin", "Trumpkin", "dwarf", None),
    ("reepicheep", "Reepicheep", "mouse", None),
    ("eustace", "Eustace Scrubb", "human", "london"),
    ("puddleglum", "Puddleglum", "marsh_wiggle", "marshes"),
    ("shasta", "Shasta", "human", "anvard"),
    ("aravis", "Aravis", "human", "tashbaan"),
    ("bree", "Bree", "horse", None),
    ("digory", "Digory Kirke", "human", "london"),
    ("polly", "Polly Plummer", "human", "london"),
    ("jill", "Jill Pole", "human", "london"),
]

ALIASES = [
    ("tumnus", "Mr. Tumnus"),
    ("jadis", "The White Witch"),
    ("jadis", "Queen of Charn"),
    ("shasta", "Cor"),
    ("digory", "Professor Kirke"),
    ("bree", "Breehy-hinny-brinny-hoohy-hah"),
]

EPITHETS = [
    ("lucy", "the Valiant"),
    ("edmund", "the Just"),
    ("peter", "the Magnificent"),
    ("susan", "the Gentle"),
    ("aslan", "the Great Lion"),
]

ROLES = [
    ("protagonist", "Protagonist", "A central character whose choices carry the book."),
    ("antagonist", "Antagonist", "A character who opposes the protagonists."),
    ("ally", "Ally", "A character who helps the protagonists."),
    ("mentor", "Mentor", "A character who guides the others."),
    ("monarch", "Monarch", "A king or queen during that book."),
    ("companion", "Companion", "A character who travels with the protagonists."),
]

# book -> character -> role names
APPEARANCES = {
    "lww": {
        "lucy": ["Protagonist", "Monarch"],
        "edmund": ["Protagonist", "Monarch"],
        "peter": ["Protagonist", "Monarch"],
        "susan": ["Protagonist", "Monarch"],
        "aslan": ["Mentor"],
        "tumnus": ["Ally"],
        "jadis": ["Antagonist"],
        "beaver": ["Ally"],
    },
    "pc": {
        "caspian": ["Protagonist", "Monarch"],
        "peter": ["Monarch"],
        "susan": ["Monarch"],
        "edmund": ["Monarch"],
        "lucy": ["Monarch"],
        "aslan": ["Mentor"],
        "trumpkin": ["Ally"],
        "reepicheep": ["Companion"],
    },
    "vdt": {
        "eustace": ["Protagonist"],
        "lucy": ["Protagonist"],
        "edmund": ["Protagonist"],
        "caspian": ["Monarch"],
        "reepicheep": ["Companion"],
        "aslan": ["Mentor"],
        "trumpkin": ["Ally"],
    },
    "sc": {
        "jill": ["Protagonist"],
        "eustace": ["Protagonist"],
        "puddleglum": ["Ally"],
        "caspian": ["Monarch"],
        "aslan": ["Mentor"],
    },
    "hhb": {
        "shasta": ["Protagonist"],
        "aravis": ["Protagonist"],
        "bree": ["Companion"],
        "aslan": ["Mentor"],
        "peter": ["Monarch"],
        "susan": ["Monarch"],
        "edmund": ["Monarch"],
        "lucy": ["Monarch"],
    },
    "mn": {
        "digory": ["Protagonist"],
        "polly": ["Protagonist"],
        "jadis": ["Antagonist"],
        "aslan": ["Mentor"],
    },
    "lb": {
        "jill": ["Ally"],
        "eustace": ["Ally"],
        "lucy": ["Ally"],
        "edmund": ["Ally"],
        "peter": ["Ally"],
        "digory": ["Ally"],
        "polly": ["Ally"],
        "aslan": ["Mentor"],
        "tumnus": ["Ally"],
        "reepicheep": ["Companion"],
    },
}

# name, book, chapter number, place, description, participant keys
EVENTS = [
    (
        "Lucy Discovers the Wardrobe",
        "lww",
        1,
        "professors_house",
        "Lucy steps into the wardrobe in the Professor's house.",
        ["lucy"],
    ),
    (
        "Lucy Enters Narnia",
        "lww",
        2,
        "lantern_waste",
        "Lucy meets Tumnus by the lamp-post in Lantern Waste.",
        ["lucy", "tumnus"],
    ),
    (
        "Edmund Meets the White Witch",
        "lww",
        4,
        "lantern_waste",
        "Jadis finds Edmund in the snow and feeds him Turkish Delight.",
        ["edmund", "jadis"],
    ),
    (
        "Dinner at the Beavers' Dam",
        "lww",
        7,
        "beavers_dam",
        "The beavers shelter the children and tell them about Aslan.",
        ["peter", "susan", "edmund", "lucy", "beaver"],
    ),
    (
        "The Death of Aslan",
        "lww",
        14,
        "stone_table",
        "Jadis kills Aslan on the Stone Table while Lucy and Susan watch.",
        ["aslan", "jadis", "lucy", "susan"],
    ),
    (
        "Aslan Returns to Life",
        "lww",
        15,
        "stone_table",
        "Deeper magic raises Aslan, and the Stone Table cracks.",
        ["aslan", "lucy", "susan"],
    ),
    (
        "The Hunting of the White Stag",
        "lww",
        17,
        "cair_paravel",
        "The four kings and queens ride out from Cair Paravel after the White Stag.",
        ["peter", "susan", "edmund", "lucy"],
    ),
    (
        "Jadis Speaks the Deplorable Word",
        "mn",
        5,
        "charn_palace",
        "Jadis tells Digory how she ended every life in Charn.",
        ["jadis", "digory"],
    ),
    (
        "Aslan Founds Narnia",
        "mn",
        9,
        "lantern_waste",
        "Aslan sings Narnia into being around the lamp-post.",
        ["aslan", "digory", "polly", "jadis"],
    ),
    (
        "Digory Plants the Tree",
        "mn",
        14,
        "lantern_waste",
        "Digory plants the apple that will protect Narnia from Jadis.",
        ["digory", "aslan", "polly"],
    ),
]

FACTIONS = [
    ("old_narnians", "Old Narnians", "narnia", "Talking beasts and the other peoples of Aslan's Narnia."),
    ("witchs_court", "The White Witch's Court", "narnia", "Jadis and those who serve her during the Long Winter."),
    ("telmarines", "The Telmarines", "narnia", "The human conquerors who rule Narnia in Caspian's youth."),
    ("calormenes", "The Calormenes", "calormen", "The people of the Calormene empire."),
    ("archenlanders", "The Archenlanders", "archenland", "The people of Archenland."),
    ("friends", "The Friends of Narnia", None, "The English friends who know Narnia and gather again at the end."),
]

# character, faction, book
MEMBERSHIPS = [
    ("lucy", "old_narnians", "lww"),
    ("peter", "old_narnians", "lww"),
    ("susan", "old_narnians", "lww"),
    ("edmund", "old_narnians", "lww"),
    ("edmund", "witchs_court", "lww"),
    ("tumnus", "old_narnians", "lww"),
    ("beaver", "old_narnians", "lww"),
    ("jadis", "witchs_court", "lww"),
    ("jadis", "witchs_court", "mn"),
    ("caspian", "telmarines", "pc"),
    ("caspian", "old_narnians", "pc"),
    ("trumpkin", "old_narnians", "pc"),
    ("reepicheep", "old_narnians", "pc"),
    ("puddleglum", "old_narnians", "sc"),
    ("aravis", "calormenes", "hhb"),
    ("shasta", "archenlanders", "hhb"),
    ("bree", "old_narnians", "hhb"),
    ("peter", "friends", "lb"),
    ("edmund", "friends", "lb"),
    ("lucy", "friends", "lb"),
    ("eustace", "friends", "lb"),
    ("jill", "friends", "lb"),
    ("digory", "friends", "lb"),
    ("polly", "friends", "lb"),
]

RELATIONSHIP_TYPES = [
    ("sibling", "Sibling", "A brother or sister."),
    ("spouse", "Spouse", "A husband or wife."),
    ("enemy", "Enemy", "A character opposed to another."),
    ("mentor", "Mentor", "A guide to another character."),
    ("ally", "Ally", "A character who stands with another."),
]

# character, related character, relationship type. Stored in both directions below.
RELATION_PAIRS = [
    ("sibling", ["peter", "susan", "edmund", "lucy"]),
    ("spouse", ["shasta", "aravis"]),
    ("enemy", ["jadis", "aslan"]),
    ("enemy", ["jadis", "peter"]),
    ("enemy", ["jadis", "edmund"]),
    ("enemy", ["jadis", "digory"]),
    ("mentor", [("aslan", "lucy"), ("aslan", "edmund"), ("aslan", "peter"), ("aslan", "digory"), ("aslan", "eustace")]),
    ("ally", [("tumnus", "lucy"), ("digory", "polly"), ("shasta", "bree"), ("jill", "puddleglum"), ("jill", "eustace")]),
]

ARTIFACT_TYPES = [
    ("weapon", "Weapon", "A sword or other arm a character bears."),
    ("vessel", "Vessel", "A ship or other craft."),
    ("magical_object", "Magical object", "An object that carries magic."),
]

ARTIFACTS = [
    ("rhindon", "Rhindon", "weapon", "Peter's sword."),
    ("horn", "Susan's Horn", "magical_object", "The horn Father Christmas gives Susan."),
    ("cordial", "Lucy's Cordial", "magical_object", "The healing cordial Father Christmas gives Lucy."),
    ("dawn_treader", "The Dawn Treader", "vessel", "Caspian's ship."),
    ("wardrobe", "The Wardrobe", "magical_object", "The wardrobe made from Narnian wood."),
    ("green_ring", "The Green Ring", "magical_object", "The ring that brings a traveler out of the Wood between the Worlds."),
    ("yellow_ring", "The Yellow Ring", "magical_object", "The ring that sends a traveler into the Wood between the Worlds."),
    ("apple", "The Apple of the Garden", "magical_object", "The apple Digory picks in the Western Garden."),
]

# artifact, book, character
CUSTODY = [
    ("rhindon", "lww", "peter"),
    ("rhindon", "pc", "peter"),
    ("horn", "lww", "susan"),
    ("horn", "pc", "caspian"),
    ("cordial", "lww", "lucy"),
    ("cordial", "pc", "lucy"),
    ("cordial", "vdt", "lucy"),
    ("dawn_treader", "vdt", "caspian"),
    ("wardrobe", "lww", "lucy"),
    ("green_ring", "mn", "digory"),
    ("yellow_ring", "mn", "digory"),
    ("apple", "mn", "digory"),
]


def clear_tables():
    CharacterBookRole.objects.all().delete()
    ArtifactCustody.objects.all().delete()
    CharacterRelationship.objects.all().delete()
    FactionMembership.objects.all().delete()
    CharacterEvent.objects.all().delete()
    CharacterEpithet.objects.all().delete()
    CharacterAlias.objects.all().delete()
    CharacterBook.objects.all().delete()
    Event.objects.all().delete()
    Character.objects.all().delete()
    Faction.objects.all().delete()
    Artifact.objects.all().delete()
    Chapter.objects.all().delete()
    Place.objects.all().delete()
    Book.objects.all().delete()
    Author.objects.all().delete()
    CharacterType.objects.all().delete()
    Role.objects.all().delete()
    Realm.objects.all().delete()
    RelationshipType.objects.all().delete()
    ArtifactType.objects.all().delete()


class Command(BaseCommand):
    help = "Replace the Narnia rows with the chronicle seed data."

    @transaction.atomic
    def handle(self, *args, **options):
        clear_tables()

        author = Author.objects.create(name="C. S. Lewis", birth_year=1898, death_year=1963)

        books = {
            key: Book.objects.create(
                author=author,
                title=title,
                publication_year=year,
                publication_order=publication_order,
                chronicle_order=chronicle_order,
            )
            for key, title, year, publication_order, chronicle_order in BOOKS
        }

        chapters = {}
        for number, title in LWW_CHAPTERS:
            chapters[("lww", number)] = Chapter.objects.create(
                book=books["lww"], chapter_number=number, title=title
            )
        for number, title in MN_CHAPTERS:
            chapters[("mn", number)] = Chapter.objects.create(
                book=books["mn"], chapter_number=number, title=title
            )

        realms = {
            key: Realm.objects.create(name=name, description=description)
            for key, name, description in REALMS
        }
        places = {
            key: Place.objects.create(
                name=name,
                realm=realms[realm_key],
                description=description,
            )
            for key, name, realm_key, description in PLACES
        }
        character_types = {
            key: CharacterType.objects.create(name=name, description=description)
            for key, name, description in CHARACTER_TYPES
        }
        characters = {
            key: Character.objects.create(
                primary_name=name,
                character_type=character_types[type_key],
                home_place=places[place_key] if place_key else None,
            )
            for key, name, type_key, place_key in CHARACTERS
        }

        for character_key, alias in ALIASES:
            CharacterAlias.objects.create(character=characters[character_key], alias=alias)
        for character_key, epithet in EPITHETS:
            CharacterEpithet.objects.create(character=characters[character_key], epithet=epithet)

        roles = {
            key: Role.objects.create(name=name, description=description)
            for key, name, description in ROLES
        }
        roles_by_name = {role.name: role for role in roles.values()}

        for book_key, cast in APPEARANCES.items():
            for character_key, role_names in cast.items():
                CharacterBook.objects.create(
                    character=characters[character_key],
                    book=books[book_key],
                )
                for role_name in role_names:
                    CharacterBookRole.objects.create(
                        character=characters[character_key],
                        book=books[book_key],
                        role=roles_by_name[role_name],
                    )

        for name, book_key, number, place_key, description, participant_keys in EVENTS:
            event = Event.objects.create(
                name=name,
                chapter=chapters[(book_key, number)],
                place=places[place_key],
                description=description,
            )
            for character_key in participant_keys:
                CharacterEvent.objects.create(character=characters[character_key], event=event)

        factions = {}
        for key, name, realm_key, description in FACTIONS:
            factions[key] = Faction.objects.create(
                name=name,
                realm=realms[realm_key] if realm_key else None,
                description=description,
            )
        for character_key, faction_key, book_key in MEMBERSHIPS:
            FactionMembership.objects.create(
                character=characters[character_key],
                faction=factions[faction_key],
                book=books[book_key],
            )

        relationship_types = {
            key: RelationshipType.objects.create(name=name, description=description)
            for key, name, description in RELATIONSHIP_TYPES
        }
        for type_key, groups in RELATION_PAIRS:
            relationship_type = relationship_types[type_key]
            if groups and isinstance(groups[0], str):
                pairs = [
                    (left, right)
                    for left in groups
                    for right in groups
                    if left != right
                ]
            elif type_key == "mentor":
                pairs = list(groups)
            else:
                pairs = [(left, right) for left, right in groups]
                pairs += [(right, left) for left, right in groups]
            for left, right in pairs:
                CharacterRelationship.objects.create(
                    character=characters[left],
                    related_character=characters[right],
                    relationship_type=relationship_type,
                )

        artifact_types = {
            key: ArtifactType.objects.create(name=name, description=description)
            for key, name, description in ARTIFACT_TYPES
        }
        artifacts = {
            key: Artifact.objects.create(
                name=name,
                artifact_type=artifact_types[type_key],
                description=description,
            )
            for key, name, type_key, description in ARTIFACTS
        }
        for artifact_key, book_key, character_key in CUSTODY:
            ArtifactCustody.objects.create(
                artifact=artifacts[artifact_key],
                book=books[book_key],
                character=characters[character_key],
            )

        for model in (
            Author,
            Book,
            Chapter,
            Realm,
            Place,
            CharacterType,
            Character,
            CharacterAlias,
            CharacterEpithet,
            Role,
            CharacterBook,
            CharacterBookRole,
            Event,
            CharacterEvent,
            Faction,
            FactionMembership,
            RelationshipType,
            CharacterRelationship,
            ArtifactType,
            Artifact,
            ArtifactCustody,
        ):
            self.stdout.write(f"{model._meta.db_table}: {model.objects.count()}")
