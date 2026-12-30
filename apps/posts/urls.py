from django.urls import path

from . import views

app_name = "posts"
urlpatterns = [
    path("posts/<int:pk>/", views.post_detail, name="detail"),
    path("posts/new/", views.post_create, name="create"),
    path("posts/<int:pk>/edit/", views.post_edit, name="edit"),
    path("posts/<int:pk>/delete/", views.post_delete, name="delete"),
    path("posts/images/<int:pk>/delete/", views.post_image_delete, name="image_delete"),
    path("posts/<int:pk>/like/", views.toggle_like, name="like"),
    path("posts/<int:pk>/comment/", views.add_comment, name="comment_add"),
    path("comments/<int:pk>/delete/", views.comment_delete, name="comment_delete"),
]
