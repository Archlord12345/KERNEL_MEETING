import datetime
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from scheduling.models import (
    AcademicYear,
    Department,
    Filiere,
    Classe,
    Room,
    Teacher,
    UE,
    TimeSlot,
    ScheduledEvent,
)

class Command(BaseCommand):
    help = "Seeds the database with demonstration data for ICT-L2 class."

    def handle(self, *args, **options):
        self.stdout.write("Starting database seeding...")

        # Utiliser get_or_create pour éviter les doublons
        # 1. Créer un utilisateur enseignant
        user, created = User.objects.get_or_create(
            username="prof.demo",
            defaults={
                'first_name': 'Demo',
                'last_name': 'Professor',
                'email': 'prof@demo.com'
            }
        )
        if created:
            user.set_password("password123")
            user.save()
            self.stdout.write(self.style.SUCCESS(f'User "{user.username}" created.'))

        # 2. Créer les entités de base
        academic_year, _ = AcademicYear.objects.get_or_create(year="2025/2026")
        department, _ = Department.objects.get_or_create(name="Génie Logiciel")
        filiere, _ = Filiere.objects.get_or_create(name="ICT for Development", department=department)
        teacher, _ = Teacher.objects.get_or_create(user=user, defaults={'department': department})
        room, _ = Room.objects.get_or_create(name="Salle TD 05", defaults={'capacity': 55})

        # 3. Créer la classe ICT-L2
        classe, _ = Classe.objects.get_or_create(
            name="ICT-L2",
            academic_year=academic_year,
            defaults={
                'filiere': filiere,
                'student_count': 50
            }
        )

        # 4. Créer une UE et l'associer à la classe
        ue, _ = UE.objects.get_or_create(
            code="ICT211",
            defaults={'name': "Programmation Web", 'semester': 1}
        )
        ue.classes.add(classe)

        # 5. Créer deux plages horaires
        timeslot1, _ = TimeSlot.objects.get_or_create(
            start_time=datetime.time(8, 0),
            end_time=datetime.time(10, 0)
        )
        timeslot2, _ = TimeSlot.objects.get_or_create(
            start_time=datetime.time(10, 0),
            end_time=datetime.time(12, 0)
        )

        # 6. Créer deux événements dans l'emploi du temps
        # S'assurer que la salle est assez grande
        if room.capacity < classe.student_count:
            self.stdout.write(self.style.WARNING(
                f"Room {room.name} capacity ({room.capacity}) is less than class size ({classe.student_count})."
            ))
            # On pourrait chercher une autre salle ici, mais pour la démo on continue.

        ScheduledEvent.objects.get_or_create(
            ue=ue,
            teacher=teacher,
            room=room,
            classe=classe,
            timeslot=timeslot1,
            date=datetime.date(2025, 9, 15), # Un lundi
        )

        ScheduledEvent.objects.get_or_create(
            ue=ue,
            teacher=teacher,
            room=room,
            classe=classe,
            timeslot=timeslot2,
            date=datetime.date(2025, 9, 17), # Un mercredi
        )

        self.stdout.write(self.style.SUCCESS("Database successfully seeded with demo data for ICT-L2."))
