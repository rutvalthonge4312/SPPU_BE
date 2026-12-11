from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = [
        "user",
        "phone_number",
        "middle_name",
        "college_name",
        "role",
        "is_onboarded",
        "created_at",
    ]
    list_filter = [
        "is_onboarded",
        "role",
        "created_at",
    ]
    search_fields = [
        "user__username",
        "user__email",
        "user__first_name",
        "user__last_name",
        "middle_name",
        "phone_number",
        "college_name",
    ]
    readonly_fields = ["created_at", "updated_at"]
