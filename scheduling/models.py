from django.db import models
from django.contrib.auth.models import User

class AcademicYear(models.Model):
    """ Ex: "2025/2026" """
    year = models.CharField(max_length=9, unique=True)

    def __str__(self):
        return self.year

class Department(models.Model):
    """ Ex: "Informatique" """
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Filiere(models.Model):
    """ Spécialité ou programme. Ex: "ICT for Development" """
    name = models.CharField(max_length=100)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)

    def __str__(self):
        return self.name

class Classe(models.Model):
    """ Ex: "ICT-L2" """
    name = models.CharField(max_length=50)
    filiere = models.ForeignKey(Filiere, on_delete=models.CASCADE)
    student_count = models.PositiveIntegerField()
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.name} ({self.academic_year})"

class Room(models.Model):
    """ Ex: "Salle 101", "Amphi 300" """
    name = models.CharField(max_length=50)
    capacity = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.name} ({self.capacity})"

class Teacher(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username

class UE(models.Model):
    """ Unité d'Enseignement (Matière). Ex: "ICT201 - Algorithmique" """
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=200)
    classes = models.ManyToManyField(Classe)
    semester = models.PositiveIntegerField(choices=[(1, 'Semestre 1'), (2, 'Semestre 2')])

    def __str__(self):
        return f"{self.code} - {self.name}"

class TimeSlot(models.Model):
    """ Plage horaire, ex: 08:00 - 10:00 """
    start_time = models.TimeField()
    end_time = models.TimeField()

    def __str__(self):
        return f"{self.start_time.strftime('%H:%M')} - {self.end_time.strftime('%H:%M')}"

class ScheduledEvent(models.Model):
    """ L'événement central de l'emploi du temps. """
    ue = models.ForeignKey(UE, on_delete=models.CASCADE)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE)
    timeslot = models.ForeignKey(TimeSlot, on_delete=models.CASCADE)
    date = models.DateField()

    class Meta:
        unique_together = [
            ('teacher', 'date', 'timeslot'),
            ('room', 'date', 'timeslot'),
            ('classe', 'date', 'timeslot'),
        ]

    def __str__(self):
        return f"{self.ue} for {self.classe} on {self.date} at {self.timeslot}"

class TeacherDesiderata(models.Model):
    """ Les souhaits d'un enseignant pour une plage horaire. """
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    timeslot = models.ForeignKey(TimeSlot, on_delete=models.CASCADE)
    is_preferred = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.teacher} preference for {self.timeslot}: {'Preferred' if self.is_preferred else 'Not wanted'}"

class ModificationLog(models.Model):
    """ Historique des modifications apportées par l'admin ou l'enseignant. """
    event = models.ForeignKey(ScheduledEvent, on_delete=models.CASCADE)
    editor = models.ForeignKey(User, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    details = models.TextField()

    def __str__(self):
        return f"Change on {self.event} by {self.editor} at {self.timestamp}"
