from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    model = CustomUser
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('enrollment_number', 'contact')}),   # is_staff already present!
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {'fields': ('enrollment_number', 'contact')}),   # no need to add is_staff, it's in parent
    )
    list_display = UserAdmin.list_display + ('enrollment_number', 'contact')
    # No 'is_admin'
