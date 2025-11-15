from django.contrib import admin
from .models import Information, Category, Tag, InformationMetadata


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name', 'description']
    list_filter = ['created_at']


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']
    list_filter = ['created_at']


class InformationMetadataInline(admin.StackedInline):
    model = InformationMetadata
    extra = 1


@admin.register(Information)
class InformationAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'priority', 'status', 'created_by', 'created_at', 'access_count']
    list_filter = ['status', 'priority', 'category', 'created_at']
    search_fields = ['title', 'description', 'content']
    filter_horizontal = ['tags']
    readonly_fields = ['created_at', 'updated_at', 'access_count']
    inlines = [InformationMetadataInline]
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'content', 'category', 'tags')
        }),
        ('Status & Priority', {
            'fields': ('priority', 'status')
        }),
        ('Files', {
            'fields': ('attachment',)
        }),
        ('Metadata', {
            'fields': ('created_by', 'created_at', 'updated_at', 'access_count'),
            'classes': ('collapse',)
        }),
    )
