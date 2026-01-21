from django.contrib import admin
from .models import (
    User,
    MedDirection,
    Doctor,
    Question,
    QuestionOption,
    UserApplication,
    UserAnswer,
    DirectionPost
)

# -----------------------------
# User admin
# -----------------------------
@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name", "username", "chat_id", "phone", "region", "is_staff")
    search_fields = ("full_name", "username", "chat_id", "phone")
    list_filter = ("is_staff", "is_active")
    ordering = ("id",)
    list_per_page = 25

# -----------------------------
# MedDirection admin
# -----------------------------
@admin.register(MedDirection)
class MedDirectionAdmin(admin.ModelAdmin):
    list_display = ("id", "title")
    search_fields = ("title",)
    list_per_page = 25

# -----------------------------
# Doctor admin
# -----------------------------
@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "direction", "phone")
    search_fields = ("name", "direction__title", "phone")
    list_filter = ("direction",)
    list_per_page = 25

# -----------------------------
# Question admin
# -----------------------------
class QuestionOptionInline(admin.TabularInline):
    model = QuestionOption
    extra = 1

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("id", "text", "direction", "order")
    search_fields = ("text",)
    list_filter = ("direction",)
    list_per_page = 25
    inlines = [QuestionOptionInline]

# -----------------------------
# QuestionOption admin (standalone)
# -----------------------------
@admin.register(QuestionOption)
class QuestionOptionAdmin(admin.ModelAdmin):
    list_display = ("id", "question", "text")
    search_fields = ("text",)
    list_filter = ("question",)
    list_per_page = 25

# -----------------------------
# UserApplication admin
# -----------------------------
class UserAnswerInline(admin.TabularInline):
    model = UserAnswer
    extra = 0

@admin.register(UserApplication)
class UserApplicationAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "direction", "is_finished", "current_question_order", "created_at")
    search_fields = ("user__full_name", "direction__title")
    list_filter = ("is_finished", "direction", "created_at")
    list_per_page = 25
    inlines = [UserAnswerInline]

# -----------------------------
# UserAnswer admin (standalone)
# -----------------------------
@admin.register(UserAnswer)
class UserAnswerAdmin(admin.ModelAdmin):
    list_display = ("id", "application", "question", "option")
    search_fields = ("application__user__full_name", "question__text")
    list_filter = ("question",)
    list_per_page = 25

# -----------------------------
# DirectionPost admin
# -----------------------------
@admin.register(DirectionPost)
class DirectionPostAdmin(admin.ModelAdmin):
    list_display = ("id", "direction", "created_at")
    search_fields = ("direction__title", "text")
    list_filter = ("direction", "created_at")
    list_per_page = 25
