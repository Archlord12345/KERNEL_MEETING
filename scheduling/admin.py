from django.contrib import admin
from .models import (
    AcademicYear,
    Department,
    Filiere,
    Classe,
    Room,
    Teacher,
    UE,
    TimeSlot,
    ScheduledEvent,
    TeacherDesiderata,
    ModificationLog,
)

# Simple registration for most models
admin.site.register(AcademicYear)
admin.site.register(Department)
admin.site.register(Filiere)
admin.site.register(TimeSlot) # TimeSlot doesn't need a complex admin
admin.site.register(TeacherDesiderata)

# Customized admin views for better usability

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('name', 'capacity')
    search_fields = ('name',)

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('user', 'department')
    search_fields = ('user__username', 'user__first_name', 'user__last_name')

@admin.register(Classe)
class ClasseAdmin(admin.ModelAdmin):
    list_display = ('name', 'filiere', 'academic_year', 'student_count')
    list_filter = ('academic_year', 'filiere__department')
    search_fields = ('name',)

@admin.register(UE)
class UEAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'semester')
    list_filter = ('semester',)
    search_fields = ('code', 'name')
    filter_horizontal = ('classes',) # Makes a better widget for ManyToMany fields

@admin.register(ScheduledEvent)
class ScheduledEventAdmin(admin.ModelAdmin):
    list_display = ('ue', 'classe', 'teacher', 'room', 'date', 'timeslot')
    list_filter = ('date', 'classe', 'teacher', 'room')
    search_fields = ('ue__name', 'classe__name', 'teacher__user__username', 'room__name')
    autocomplete_fields = ['ue', 'teacher', 'room', 'classe'] # Timeslot is a dropdown, not autocomplete

@admin.register(ModificationLog)
class ModificationLogAdmin(admin.ModelAdmin):
    list_display = ('event', 'editor', 'timestamp')
    list_filter = ('editor',)
    readonly_fields = ('event', 'editor', 'timestamp', 'details') # Logs should be immutable
