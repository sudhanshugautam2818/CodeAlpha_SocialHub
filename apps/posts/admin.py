from django.contrib import admin

from .models import Comment, Like, Post, PostImage


class PostImageInline(admin.TabularInline):
    model = PostImage
    extra = 0
    max_num = 5


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("id", "author", "created_at")
    list_filter = ("created_at",)
    search_fields = ("author__username", "caption")
    inlines = [PostImageInline]


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ("user", "post", "created_at")
    search_fields = ("user__username", "post__caption")


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("author", "post", "created_at")
    search_fields = ("author__username", "body")
