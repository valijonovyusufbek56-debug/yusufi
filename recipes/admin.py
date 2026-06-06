from django.contrib import admin
from .models import Recipe, Like, Comment

@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_by', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('title', 'description')

@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ('recipe', 'user', 'created_at')

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('recipe', 'user', 'created_at')
    search_fields = ('text',)