from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse
from .models import Classe, ScheduledEvent, TimeSlot, TeacherDesiderata, Room
from .forms import DesiderataForm
import datetime

def is_admin(user):
    return user.is_staff

@user_passes_test(is_admin)
def get_available_rooms(request):
    date_str = request.GET.get('date')
    timeslot_id = request.GET.get('timeslot')
    classe_id = request.GET.get('classe')

    if not all([date_str, timeslot_id, classe_id]):
        return JsonResponse({'error': 'Missing parameters'}, status=400)

    try:
        date = datetime.datetime.strptime(date_str, '%Y-%m-%d').date()
        classe = Classe.objects.get(id=classe_id)

        # 1. Trouver les salles déjà occupées
        occupied_rooms = ScheduledEvent.objects.filter(
            date=date,
            timeslot_id=timeslot_id
        ).values_list('room_id', flat=True)

        # 2. Filtrer les salles par capacité et disponibilité
        available_rooms = Room.objects.filter(
            capacity__gte=classe.student_count
        ).exclude(
            id__in=occupied_rooms
        )

        return JsonResponse(list(available_rooms.values('id', 'name', 'capacity')), safe=False)

    except (ValueError, Classe.DoesNotExist):
        return JsonResponse({'error': 'Invalid parameters'}, status=400)


@user_passes_test(is_admin)
def schedule_creation_view(request):
    if request.method == 'POST':
        form = ScheduleEventForm(request.POST)

        # Logique cruciale : Mettre à jour le queryset de la salle avant validation
        date = request.POST.get('date')
        timeslot_id = request.POST.get('timeslot')
        classe_id = request.POST.get('classe')

        if all([date, timeslot_id, classe_id]):
            classe = Classe.objects.get(id=classe_id)
            occupied_rooms = ScheduledEvent.objects.filter(
                date=date,
                timeslot_id=timeslot_id
            ).values_list('room_id', flat=True)

            form.fields['room'].queryset = Room.objects.filter(
                capacity__gte=classe.student_count
            ).exclude(id__in=occupied_rooms)

        if form.is_valid():
            form.save()
            # On pourrait ajouter un message de succès ici
            return redirect('scheduling:timetable')
    else:
        form = ScheduleEventForm()

    return render(request, 'scheduling/schedule_create_form.html', {'form': form})

@login_required
def desiderata_view(request):
    teacher = request.user.teacher
    if request.method == 'POST':
        form = DesiderataForm(request.POST)
        if form.is_valid():
            # Supprimer les anciennes préférences
            TeacherDesiderata.objects.filter(teacher=teacher).delete()
            # Ajouter les nouvelles
            for slot in form.cleaned_data['preferred_slots']:
                TeacherDesiderata.objects.create(teacher=teacher, timeslot=slot, is_preferred=True)
            return redirect('scheduling:timetable') # Rediriger vers une page de succès
    else:
        # Pré-remplir avec les préférences existantes
        initial_data = {
            'preferred_slots': TeacherDesiderata.objects.filter(teacher=teacher, is_preferred=True).values_list('timeslot_id', flat=True)
        }
        form = DesiderataForm(initial=initial_data)

    return render(request, 'scheduling/desiderata_form.html', {'form': form})

def timetable_view(request):
    # Récupérer tous les objets nécessaires pour les filtres
    classes = Classe.objects.select_related('filiere', 'academic_year').order_by('name')

    # Récupérer les paramètres du GET
    selected_class_id = request.GET.get('classe')

    events = []
    days_of_week = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
    timeslots = TimeSlot.objects.order_by('start_time')

    schedule = {slot: {day: None for day in days_of_week} for slot in timeslots}

    if selected_class_id:
        # Filtrer les événements pour la classe sélectionnée
        # Pour la simplicité de la démo, on prend une semaine fixe
        # Une vraie application aurait un sélecteur de semaine
        start_of_week = datetime.date(2025, 9, 15) # Le lundi de notre démo
        end_of_week = start_of_week + datetime.timedelta(days=6)

        queryset = ScheduledEvent.objects.filter(
            classe_id=selected_class_id,
            date__range=[start_of_week, end_of_week]
        ).select_related('ue', 'teacher', 'room', 'timeslot')

        # Organiser les événements dans une grille
        for event in queryset:
            day_index = event.date.weekday() # 0 = Lundi
            day_name = days_of_week[day_index]
            schedule[event.timeslot][day_name] = event

    context = {
        'classes': classes,
        'selected_class_id': int(selected_class_id) if selected_class_id else None,
        'schedule': schedule,
        'timeslots': timeslots,
        'days_of_week': days_of_week,
    }

    return render(request, 'scheduling/timetable.html', context)
