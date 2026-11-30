from dataclasses import dataclass
from urllib.parse import quote, unquote

from django.core.exceptions import FieldDoesNotExist
from django.db import models
from django.db.models import AutoField, ForeignKey, TextField
from django.db.models.fields.composite import CompositePrimaryKey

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


@dataclass(frozen=True)
class Resource:
    slug: str
    label: str
    model: type[models.Model]

    @property
    def table(self):
        return self.model._meta.db_table


RESOURCES = [
    Resource("authors", "Authors", Author),
    Resource("books", "Books", Book),
    Resource("chapters", "Chapters", Chapter),
    Resource("realms", "Realms", Realm),
    Resource("places", "Places", Place),
    Resource("character-types", "Character types", CharacterType),
    Resource("characters", "Characters", Character),
    Resource("character-aliases", "Character aliases", CharacterAlias),
    Resource("character-epithets", "Character epithets", CharacterEpithet),
    Resource("roles", "Roles", Role),
    Resource("character-books", "Character books", CharacterBook),
    Resource("character-book-roles", "Character book roles", CharacterBookRole),
    Resource("events", "Events", Event),
    Resource("character-events", "Character events", CharacterEvent),
    Resource("factions", "Factions", Faction),
    Resource("faction-memberships", "Faction memberships", FactionMembership),
    Resource("relationship-types", "Relationship types", RelationshipType),
    Resource("character-relationships", "Character relationships", CharacterRelationship),
    Resource("artifact-types", "Artifact types", ArtifactType),
    Resource("artifacts", "Artifacts", Artifact),
    Resource("artifact-custody", "Artifact custody", ArtifactCustody),
]

BY_SLUG = {resource.slug: resource for resource in RESOURCES}


def pk_names(model):
    pk = model._meta.pk
    if isinstance(pk, CompositePrimaryKey):
        return list(pk.field_names)
    return [pk.name]


def concrete_fields(model):
    fields = []
    for field in model._meta.fields:
        if field.column is None or isinstance(field, AutoField):
            continue
        fields.append(field)
    return fields


def mutable_fields(model):
    keys = set(pk_names(model))
    return [field for field in concrete_fields(model) if field.name not in keys]


def list_fields(model):
    return [field for field in concrete_fields(model) if not isinstance(field, TextField)]


def can_update(model):
    return bool(concrete_fields(model))


def object_queryset(model):
    related = [
        field.name for field in model._meta.fields if isinstance(field, ForeignKey)
    ]
    queryset = model.objects.select_related(*related) if related else model.objects.all()
    order = []
    for candidate in ("name", "title", "primary_name", "alias", "epithet"):
        try:
            model._meta.get_field(candidate)
        except FieldDoesNotExist:
            continue
        order.append(candidate)
        break
    if not order:
        order = [model._meta.get_field(name).attname for name in pk_names(model)]
    return queryset.order_by(*order)


def display_value(obj, field):
    value = getattr(obj, field.name)
    if value is None or value == "":
        return "—"
    return str(value)


def encode_object_key(obj):
    parts = []
    for name in pk_names(type(obj)):
        field = obj._meta.get_field(name)
        parts.append(quote(str(getattr(obj, field.attname)), safe=""))
    return "~".join(parts)


def get_object(model, object_key):
    names = pk_names(model)
    parts = object_key.split("~")
    if len(parts) != len(names):
        return None
    lookup = {}
    for name, part in zip(names, parts):
        field = model._meta.get_field(name)
        lookup[field.attname] = field.to_python(unquote(part))
    try:
        return object_queryset(model).get(**lookup)
    except (model.DoesNotExist, ValueError, TypeError):
        return None
