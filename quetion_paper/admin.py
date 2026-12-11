from django.contrib import admin
from .models import Branch, Pattern, QuestionPaper, SyllabusData


@admin.register(Pattern)
class PatternAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "is_active", "created_by", "created_at"]
    list_filter = ["is_active"]
    search_fields = ["name", "created_by"]


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "code", "is_active", "created_at"]
    list_filter = ["is_active"]
    search_fields = ["name", "code"]

@admin.register(SyllabusData)
class SyllabusDataAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "year", "branch", "pattern", "is_active", "created_at"]
    list_filter = ["year", "branch", "pattern", "is_active"]
    search_fields = ["name", "description"]

@admin.register(QuestionPaper)
class QuestionPaperAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "title",
        "subject",
        "pattern",
        "branch",
        "year",
        "semester",
        "exam_year",
        "created_at",
    ]
    list_filter = ["year", "pattern", "branch", "semester", "exam_year"]
    search_fields = ["title", "subject", "year", "exam_year"]
    readonly_fields = ["created_at", "updated_at"]
