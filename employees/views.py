from django.shortcuts import render, get_object_or_404
from .models import Employe, Departement, Poste
from django.db.models import Count
from django.contrib.auth.decorators import login_required

@login_required
def dashboard(request):
    total_employees = Employe.objects.count()
    departements = Departement.objects.annotate(num_employees=Count('postes__employes'))
    context = {
        'total_employees': total_employees,
        'departements': departements,
    }
    return render(request, 'employees/dashboard.html', context)

@login_required
def employee_list(request):
    employees = Employe.objects.all().select_related('poste', 'poste__departement')
    return render(request, 'employees/employee_list.html', {'employees': employees})

@login_required
def employee_detail(request, pk):
    employee = get_object_or_404(Employe.objects.select_related('poste', 'poste__departement'), pk=pk)
    return render(request, 'employees/employee_detail.html', {'employee': employee})
