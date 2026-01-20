from django import forms
from .models import TimeSlot, UE, Teacher, Classe, Room, ScheduledEvent

class ScheduleEventForm(forms.ModelForm):
    room = forms.ModelChoiceField(
        queryset=Room.objects.none(), # Sera rempli par JS
        label="Salle (remplissage automatique)"
    )

    class Meta:
        model = ScheduledEvent
        fields = ['ue', 'teacher', 'classe', 'date', 'timeslot', 'room']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }

class DesiderataForm(forms.Form):
    preferred_slots = forms.ModelMultipleChoiceField(
        queryset=TimeSlot.objects.order_by('start_time'),
        widget=forms.CheckboxSelectMultiple,
        label="Vos plages horaires préférées",
        required=False
    )
