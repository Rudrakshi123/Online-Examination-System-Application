from django.contrib import admin
from .models import Subject, Question, ExamSession, EmployeeAnswer

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'duration_minutes', 'total_questions', 'passing_marks', 'created_at')
    list_per_page = 20
    search_fields = ('name',)

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('subject', 'text', 'marks', 'created_at')
    list_filter = ('subject',)
    search_fields = ('text', 'subject__name')

@admin.register(ExamSession)
class ExamSessionAdmin(admin.ModelAdmin):
    list_display = ('employee', 'subject', 'start_time', 'is_completed', 'obtained_marks', 'percentage')
    list_filter = ('subject', 'is_completed', 'start_time')
    search_fields = ('employee__username', 'subject__name')
    actions = ['mark_selected_passed']

    def mark_selected_passed(self, request, queryset):
        updated = queryset.update(is_completed=True)
        self.message_user(request, f"{updated} session(s) marked as passed.")
    mark_selected_passed.short_description = "Mark selected sessions as Passed"

    def has_delete_permission(self, request, obj=None):
        # Only superusers can delete ExamSession records
        return request.user.is_superuser

@admin.register(EmployeeAnswer)
class EmployeeAnswerAdmin(admin.ModelAdmin):
    list_display = ('exam_session', 'question', 'selected_answer', 'is_correct', 'answered_at')
    list_filter = ('answered_at',)

   

    search_fields = ('exam_session__employee__username',)
