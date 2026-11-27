from django.urls import path

from narnia import views

app_name = "narnia"

urlpatterns = [
    path("", views.home, name="home"),
    path("joins/", views.joined_cast, name="joins"),
    path("roster/", views.character_roster, name="roster"),
    path("cast/", views.cast_of_book, name="cast"),
    path("<slug:resource_slug>/", views.object_list, name="list"),
    path("<slug:resource_slug>/new/", views.object_create, name="create"),
    path("<slug:resource_slug>/<path:object_key>/edit/", views.object_update, name="edit"),
    path("<slug:resource_slug>/<path:object_key>/delete/", views.object_delete, name="delete"),
]
