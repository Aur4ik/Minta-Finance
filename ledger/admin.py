from django.contrib import admin
from .models import Entry, Category


@admin.register(Entry)
class EntryAdmin(admin.ModelAdmin):
    list_display = ('title','owner','category','kind','amount','date')
    search_fields = ('title','owner__username')
    list_filter = ('kind','category','date','owner')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name','id')
    search_fields = ('name',)
    list_filter = ('name',)

admin.site.site_header = "Управление Minta"
admin.site.site_title = "Minta"
