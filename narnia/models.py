from django.db import models
from django.db.models import F, Q


class Author(models.Model):
    author_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255, unique=True)
    birth_year = models.IntegerField()
    death_year = models.IntegerField()

    class Meta:
        db_table = "authors"
        constraints = [
            models.CheckConstraint(
                condition=Q(birth_year__gte=1)
                & Q(death_year__gte=1)
                & Q(death_year__gte=F("birth_year")),
                name="authors_years_check",
                violation_error_message="The death year has to be the same as or later than the birth year, and both years have to be at least 1.",
            ),
        ]

    def __str__(self):
        return self.name


class Book(models.Model):
    book_id = models.AutoField(primary_key=True)
    author = models.ForeignKey(Author, on_delete=models.PROTECT)
    title = models.CharField(max_length=255, unique=True)
    publication_year = models.IntegerField()
    publication_order = models.IntegerField(unique=True)
    chronicle_order = models.IntegerField(unique=True)

    class Meta:
        db_table = "books"
        constraints = [
            models.CheckConstraint(
                condition=Q(publication_year__gte=1)
                & Q(publication_order__gte=1)
                & Q(chronicle_order__gte=1),
                name="books_year_and_order_check",
                violation_error_message="The publication year and both orders have to be at least 1.",
            ),
        ]

    def __str__(self):
        return self.title


class Chapter(models.Model):
    chapter_id = models.AutoField(primary_key=True)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    chapter_number = models.IntegerField()
    title = models.CharField(max_length=255)

    class Meta:
        db_table = "chapters"
        constraints = [
            models.UniqueConstraint(
                fields=["book", "chapter_number"],
                name="chapters_book_number_uk",
            ),
            models.CheckConstraint(
                condition=Q(chapter_number__gte=1),
                name="chapters_number_check",
                violation_error_message="The chapter number has to be at least 1.",
            ),
        ]

    def __str__(self):
        return self.title


class Realm(models.Model):
    realm_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField()

    class Meta:
        db_table = "realms"

    def __str__(self):
        return self.name


class Place(models.Model):
    place_id = models.AutoField(primary_key=True)
    realm = models.ForeignKey(Realm, on_delete=models.PROTECT)
    name = models.CharField(max_length=255)
    description = models.TextField()

    class Meta:
        db_table = "places"
        constraints = [
            models.UniqueConstraint(
                fields=["realm", "name"],
                name="places_realm_name_uk",
            ),
        ]

    def __str__(self):
        return self.name


class CharacterType(models.Model):
    character_type_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField()

    class Meta:
        db_table = "character_types"

    def __str__(self):
        return self.name


class Character(models.Model):
    character_id = models.AutoField(primary_key=True)
    primary_name = models.CharField(max_length=255)
    character_type = models.ForeignKey(CharacterType, on_delete=models.PROTECT)
    home_place = models.ForeignKey(
        Place,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="natives",
    )

    class Meta:
        db_table = "characters"
        indexes = [
            models.Index(fields=["primary_name"], name="characters_primary_name_idx"),
        ]

    def __str__(self):
        return self.primary_name


class CharacterAlias(models.Model):
    character_alias_id = models.AutoField(primary_key=True)
    character = models.ForeignKey(Character, on_delete=models.CASCADE)
    alias = models.CharField(max_length=255)

    class Meta:
        db_table = "character_aliases"
        constraints = [
            models.UniqueConstraint(
                fields=["character", "alias"],
                name="character_aliases_character_alias_uk",
            ),
        ]

    def __str__(self):
        return self.alias


class CharacterEpithet(models.Model):
    pk = models.CompositePrimaryKey("character", "epithet")
    character = models.ForeignKey(Character, on_delete=models.CASCADE)
    epithet = models.CharField(max_length=255)

    class Meta:
        db_table = "character_epithets"

    def __str__(self):
        return self.epithet


class Role(models.Model):
    role_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField()

    class Meta:
        db_table = "roles"

    def __str__(self):
        return self.name


class CharacterBook(models.Model):
    pk = models.CompositePrimaryKey("character", "book")
    character = models.ForeignKey(Character, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)

    class Meta:
        db_table = "character_books"


class CharacterBookRole(models.Model):
    pk = models.CompositePrimaryKey("character", "book", "role")
    character = models.ForeignKey(
        Character,
        on_delete=models.CASCADE,
        related_name="book_roles",
    )
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name="character_roles",
    )
    role = models.ForeignKey(Role, on_delete=models.PROTECT)
    appearance = models.ForeignObject(
        CharacterBook,
        on_delete=models.CASCADE,
        from_fields=["character", "book"],
        to_fields=["character", "book"],
        related_name="role_assignments",
    )

    class Meta:
        db_table = "character_book_roles"


class Event(models.Model):
    event_id = models.AutoField(primary_key=True)
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE)
    place = models.ForeignKey(Place, on_delete=models.PROTECT)
    name = models.CharField(max_length=255)
    description = models.TextField()

    class Meta:
        db_table = "events"

    def __str__(self):
        return self.name


class CharacterEvent(models.Model):
    pk = models.CompositePrimaryKey("character", "event")
    character = models.ForeignKey(Character, on_delete=models.CASCADE)
    event = models.ForeignKey(Event, on_delete=models.CASCADE)

    class Meta:
        db_table = "character_events"


class Faction(models.Model):
    faction_id = models.AutoField(primary_key=True)
    realm = models.ForeignKey(
        Realm,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="factions",
    )
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField()

    class Meta:
        db_table = "factions"

    def __str__(self):
        return self.name


class FactionMembership(models.Model):
    pk = models.CompositePrimaryKey("character", "faction", "book")
    character = models.ForeignKey(Character, on_delete=models.CASCADE)
    faction = models.ForeignKey(Faction, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)

    class Meta:
        db_table = "faction_memberships"


class RelationshipType(models.Model):
    relationship_type_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField()

    class Meta:
        db_table = "relationship_types"

    def __str__(self):
        return self.name


class CharacterRelationship(models.Model):
    pk = models.CompositePrimaryKey(
        "character", "related_character", "relationship_type"
    )
    character = models.ForeignKey(
        Character,
        on_delete=models.CASCADE,
        related_name="relationships_from",
    )
    related_character = models.ForeignKey(
        Character,
        on_delete=models.CASCADE,
        related_name="relationships_to",
    )
    relationship_type = models.ForeignKey(RelationshipType, on_delete=models.PROTECT)

    class Meta:
        db_table = "character_relationships"
        constraints = [
            models.CheckConstraint(
                condition=~Q(character=F("related_character")),
                name="character_relationships_distinct_check",
                violation_error_message="The two ends of a relationship have to be different characters.",
            ),
        ]


class ArtifactType(models.Model):
    artifact_type_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField()

    class Meta:
        db_table = "artifact_types"

    def __str__(self):
        return self.name


class Artifact(models.Model):
    artifact_id = models.AutoField(primary_key=True)
    artifact_type = models.ForeignKey(ArtifactType, on_delete=models.PROTECT)
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField()

    class Meta:
        db_table = "artifacts"

    def __str__(self):
        return self.name


class ArtifactCustody(models.Model):
    pk = models.CompositePrimaryKey("artifact", "book", "character")
    artifact = models.ForeignKey(Artifact, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    character = models.ForeignKey(Character, on_delete=models.CASCADE)

    class Meta:
        db_table = "artifact_custody"


class CharacterRoster(models.Model):
    """Rows from the character_roster view: one character in one book."""

    pk = models.CompositePrimaryKey("character_id", "book_id")
    character_id = models.IntegerField()
    book_id = models.IntegerField()
    primary_name = models.CharField(max_length=255)
    character_type = models.CharField(max_length=255)
    book_title = models.CharField(max_length=255)
    chronicle_order = models.IntegerField()
    home_place = models.CharField(max_length=255, null=True)
    realm_name = models.CharField(max_length=255, null=True)

    class Meta:
        managed = False
        db_table = "character_roster"

    def __str__(self):
        return f"{self.primary_name} in {self.book_title}"
