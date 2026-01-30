from django.contrib import admin
from .models import Departement, Poste, Employe

@admin.register(Departement)
class DepartementAdmin(admin.ModelAdmin):
    list_display = ('nom', 'code')
    search_fields = ('nom', 'code')

@admin.register(Poste)
class PosteAdmin(admin.ModelAdmin):
    list_display = ('titre', 'departement')
    list_filter = ('departement',)
    search_fields = ('titre',)

@admin.register(Employe)
class EmployeAdmin(admin.ModelAdmin):
    list_display = ('nom', 'prenom', 'email', 'poste', 'date_embauche')
    list_filter = ('poste__departement', 'poste', 'date_embauche')
    search_fields = ('nom', 'prenom', 'email')
