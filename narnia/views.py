from urllib.parse import urlencode

from django.core.paginator import Paginator
from django.db import IntegrityError
from django.db.models import ProtectedError
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from narnia.crud import (
    BY_SLUG,
    RESOURCES,
    can_update,
    concrete_fields,
    display_value,
    encode_object_key,
    get_object,
    list_fields,
    mutable_fields,
    object_queryset,
    pk_names,
)
from narnia.forms import model_form
from narnia.models import Book, CharacterBookRole, CharacterRoster
from narnia.queries import call_cast_of_book


def home(request):
    cards = [
        {"resource": resource, "count": resource.model.objects.count()}
        for resource in RESOURCES
    ]
    return render(request, "narnia/home.html", {"cards": cards})


def joined_cast(request):
    books = Book.objects.order_by("chronicle_order")
    selected = _selected_book(books, request.GET.get("book"))
    queryset = (
        CharacterBookRole.objects.select_related(
            "character__character_type",
            "character__home_place__realm",
            "book__author",
            "role",
        )
        .order_by("book__chronicle_order", "character__primary_name", "role__name")
    )
    if selected is not None:
        queryset = queryset.filter(book=selected)
    page = Paginator(queryset, 20).get_page(request.GET.get("page"))
    rows = [_cast_row(role) for role in page.object_list]
    book_id = selected.book_id if selected else ""
    return render(
        request,
        "narnia/joins.html",
        {
            "join_page": True,
            "books": books,
            "selected_book_id": book_id,
            "columns": [
                "Character",
                "Type",
                "Home",
                "Realm",
                "Role",
                "Book",
                "Author",
            ],
            "tables": [
                "character_book_roles",
                "characters",
                "character_types",
                "places",
                "realms",
                "books",
                "authors",
                "roles",
            ],
            "rows": rows,
            "page": page,
            "previous_query": _page_query(book_id, page.previous_page_number())
            if page.has_previous()
            else "",
            "next_query": _page_query(book_id, page.next_page_number())
            if page.has_next()
            else "",
        },
    )


def character_roster(request):
    books = Book.objects.order_by("chronicle_order")
    title = _selected_title(books, request.GET.get("book"))
    queryset = CharacterRoster.objects.order_by("chronicle_order", "primary_name")
    if title:
        queryset = queryset.filter(book_title=title)
    page = Paginator(queryset, 20).get_page(request.GET.get("page"))
    rows = [
        [
            row.primary_name,
            row.character_type,
            row.book_title,
            row.chronicle_order,
            row.home_place or "",
            row.realm_name or "",
        ]
        for row in page.object_list
    ]
    return render(
        request,
        "narnia/roster.html",
        {
            "roster_page": True,
            "books": books,
            "selected_title": title,
            "columns": ["Character", "Type", "Book", "Chronicle order", "Home", "Realm"],
            "rows": rows,
            "page": page,
            "previous_query": _page_query(title, page.previous_page_number())
            if page.has_previous()
            else "",
            "next_query": _page_query(title, page.next_page_number())
            if page.has_next()
            else "",
        },
    )


def cast_of_book(request):
    books = Book.objects.order_by("chronicle_order")
    title = _selected_title(books, request.GET.get("book"))
    columns = []
    rows = []
    if title:
        raw_columns, raw_rows = call_cast_of_book(title)
        columns = [_procedure_column(name) for name in raw_columns]
        rows = [["" if value is None else value for value in row] for row in raw_rows]
    return render(
        request,
        "narnia/cast.html",
        {
            "cast_page": True,
            "books": books,
            "selected_title": title,
            "columns": columns,
            "rows": rows,
        },
    )


def object_list(request, resource_slug):
    resource = _resource_or_404(resource_slug)
    queryset = object_queryset(resource.model)
    page = Paginator(queryset, 15).get_page(request.GET.get("page"))
    columns = list_fields(resource.model)
    rows = []
    for obj in page.object_list:
        key = encode_object_key(obj)
        rows.append(
            {
                "cells": [display_value(obj, field) for field in columns],
                "edit_url": (
                    reverse("narnia:edit", args=[resource.slug, key])
                    if can_update(resource.model)
                    else ""
                ),
                "delete_url": reverse("narnia:delete", args=[resource.slug, key]),
            }
        )
    return render(
        request,
        "narnia/list.html",
        {
            "resource": resource,
            "columns": columns,
            "rows": rows,
            "page": page,
            "can_update": can_update(resource.model),
        },
    )


@require_http_methods(["GET", "POST"])
def object_create(request, resource_slug):
    resource = _resource_or_404(resource_slug)
    form_type = model_form(resource.model)
    form = form_type(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            form.save()
        except IntegrityError as exc:
            form.add_error(None, _integrity_message(exc))
        else:
            return redirect("narnia:list", resource.slug)
    return render(
        request,
        "narnia/form.html",
        {"resource": resource, "form": form, "heading": f"Add to {resource.label}"},
    )


@require_http_methods(["GET", "POST"])
def object_update(request, resource_slug, object_key):
    resource = _resource_or_404(resource_slug)
    if not can_update(resource.model):
        return redirect("narnia:list", resource.slug)
    obj = get_object(resource.model, object_key)
    if obj is None:
        raise Http404
    original_key = _key_lookup(obj)
    heading = f"Edit {obj}"
    form_type = model_form(resource.model, update=True)
    form = form_type(request.POST or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        try:
            _save_update(form, original_key)
        except IntegrityError as exc:
            form.add_error(None, _integrity_message(exc))
        except LookupError:
            form.add_error(None, "That row is no longer there.")
        else:
            return redirect("narnia:list", resource.slug)
    return render(
        request,
        "narnia/form.html",
        {"resource": resource, "form": form, "heading": heading},
    )


@require_http_methods(["GET", "POST"])
def object_delete(request, resource_slug, object_key):
    resource = _resource_or_404(resource_slug)
    obj = get_object(resource.model, object_key)
    if obj is None:
        raise Http404
    error = ""
    if request.method == "POST":
        try:
            obj.delete()
        except ProtectedError:
            error = "Other rows still point at this one, so it cannot be deleted."
        except IntegrityError as exc:
            error = _integrity_message(exc)
        else:
            return redirect("narnia:list", resource.slug)
    return render(
        request,
        "narnia/confirm_delete.html",
        {"resource": resource, "object": obj, "error": error},
    )


def _resource_or_404(slug):
    try:
        return BY_SLUG[slug]
    except KeyError as exc:
        raise Http404 from exc


def _key_lookup(obj):
    lookup = {}
    for name in pk_names(type(obj)):
        field = obj._meta.get_field(name)
        lookup[field.attname] = getattr(obj, field.attname)
    return lookup


def _save_update(form, original_key):
    model = form.instance.__class__
    if mutable_fields(model):
        form.save()
        return
    updated = form.save(commit=False)
    new_values = {
        field.attname: getattr(updated, field.attname)
        for field in concrete_fields(model)
    }
    if model.objects.filter(**original_key).update(**new_values) != 1:
        raise LookupError


def _mysql_code(exc):
    if not exc.args:
        return None
    code = exc.args[0]
    if isinstance(code, int):
        return code
    return None


def _integrity_message(exc):
    code = _mysql_code(exc)
    if code == 1062:
        return "That row is already there."
    if code == 1451:
        return "Other rows still point at this one, so it cannot be changed."
    if code == 1452:
        return "That choice does not match a row it has to point at."
    if code == 3819:
        return "That row breaks a rule. Check the years, the orders, or that the two ends of a relationship are different characters."
    return "The database rejected that row. Check for a duplicate or a broken rule."


def _selected_title(books, raw_title):
    if raw_title and books.filter(title=raw_title).exists():
        return raw_title
    return ""


def _procedure_column(name):
    labels = {
        "primary_name": "Character",
        "character_type": "Type",
        "role_name": "Role",
    }
    return labels.get(name, name)


def _selected_book(books, raw_book_id):
    if not raw_book_id:
        return None
    try:
        book_id = int(raw_book_id)
    except (TypeError, ValueError):
        return None
    return books.filter(book_id=book_id).first()


def _cast_row(role):
    home = role.character.home_place
    return {
        "character": role.character.primary_name,
        "character_type": role.character.character_type.name,
        "place": home.name if home else "",
        "realm": home.realm.name if home else "",
        "role": role.role.name,
        "book": role.book.title,
        "author": role.book.author.name,
    }


def _page_query(book_id, page_number):
    params = {}
    if book_id:
        params["book"] = book_id
    if page_number:
        params["page"] = page_number
    return urlencode(params)
