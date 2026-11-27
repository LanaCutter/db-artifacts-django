from django.core.management.base import BaseCommand

from narnia.models import (
    Character,
    CharacterBookRole,
    CharacterRoster,
    CharacterType,
    Place,
)
from narnia.queries import call_cast_of_book


class Command(BaseCommand):
    help = "Run CRUD, a multi-table join, the character_roster view, and cast_of_book."

    def handle(self, *args, **options):
        self.run_crud()
        self.run_join()
        self.run_view()
        self.run_procedure()

    def run_crud(self):
        Character.objects.filter(primary_name__in=["Maugrim", "Fenris Ulf"]).delete()
        CharacterType.objects.filter(name="Wolf").delete()

        self.stdout.write("Creation:\n")
        wolf = CharacterType.objects.create(
            name="Wolf",
            description="A wolf, such as the captain of the White Witch's secret police.",
        )
        lantern_waste = Place.objects.get(name="Lantern Waste")
        maugrim = Character.objects.create(
            primary_name="Maugrim",
            character_type=wolf,
            home_place=lantern_waste,
        )
        self.stdout.write(f"Created: {maugrim.primary_name} - {wolf.name}")

        self.stdout.write("\nReading:\n")
        found = Character.objects.get(primary_name="Maugrim")
        self.stdout.write(
            f"Gotten: {found.primary_name} - {found.character_type.name} - {found.home_place.name}"
        )

        self.stdout.write("\nUpdating:\n")
        found.primary_name = "Fenris Ulf"
        found.save()
        found.refresh_from_db()
        self.stdout.write(f"Updated: {found.primary_name} - {found.character_type.name}")

        self.stdout.write("\nDeleting:\n")
        found.delete()
        wolf.delete()
        still_there = Character.objects.filter(primary_name="Fenris Ulf").exists()
        self.stdout.write(f"Fenris Ulf remains: {still_there}\n")

    def run_join(self):
        self.stdout.write("\nMultiple joins:\n")
        cast = (
            CharacterBookRole.objects.filter(
                book__title="The Lion, the Witch and the Wardrobe"
            )
            .select_related(
                "character__character_type",
                "character__home_place__realm",
                "book__author",
                "role",
            )
            .order_by("character__primary_name", "role__name")
        )
        for row in cast:
            home = row.character.home_place
            realm = home.realm.name if home else ""
            place = home.name if home else ""
            self.stdout.write(
                f"{row.character.primary_name} - {row.character.character_type.name} - "
                f"{place} - {realm} - {row.role.name} - {row.book.title} - "
                f"{row.book.author.name}"
            )
        self.stdout.write("")

    def run_view(self):
        self.stdout.write("View character_roster:\n")
        roster = CharacterRoster.objects.filter(
            book_title="Prince Caspian"
        ).order_by("primary_name")
        for row in roster:
            home = row.home_place or ""
            realm = row.realm_name or ""
            self.stdout.write(
                f"{row.primary_name} - {row.character_type} - {row.book_title} - "
                f"{home} - {realm}"
            )
        self.stdout.write("")

    def run_procedure(self):
        self.stdout.write("Stored procedure cast_of_book:\n")
        columns, rows = call_cast_of_book("The Magician's Nephew")
        self.stdout.write(" | ".join(columns))
        for row in rows:
            self.stdout.write(" | ".join(str(value) for value in row))
        self.stdout.write("")
