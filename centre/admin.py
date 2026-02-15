from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import AttendanceRecord, Book, BorrowRecord, CityReport, Grade, SponsorMessage, Student, Subsidy, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Rôle et statut", {'fields': ('role', 'is_suspended')}),)
    list_display = ('username', 'email', 'role', 'is_active', 'is_suspended')
    list_filter = ('role', 'is_active', 'is_suspended')


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'level', 'is_active', 'parent', 'sponsor')
    search_fields = ('first_name', 'last_name', 'rfid_uid')
    list_filter = ('level', 'is_active')


admin.site.register(AttendanceRecord)
admin.site.register(Book)
admin.site.register(BorrowRecord)
admin.site.register(Grade)
admin.site.register(SponsorMessage)
admin.site.register(Subsidy)
admin.site.register(CityReport)
