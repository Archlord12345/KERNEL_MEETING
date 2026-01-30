from django.db import models

class Departement(models.Model):
    nom = models.CharField(max_length=100, verbose_name="Nom du département")
    code = models.CharField(max_length=10, unique=True, verbose_name="Code")

    def __str__(self):
        return self.nom

    class Meta:
        verbose_name = "Département"

class Poste(models.Model):
    titre = models.CharField(max_length=100, verbose_name="Titre du poste")
    departement = models.ForeignKey(Departement, on_delete=models.CASCADE, related_name='postes', verbose_name="Département")

    def __str__(self):
        return f"{self.titre} ({self.departement.nom})"

    class Meta:
        verbose_name = "Poste"

class Employe(models.Model):
    nom = models.CharField(max_length=100, verbose_name="Nom")
    prenom = models.CharField(max_length=100, verbose_name="Prénom")
    email = models.EmailField(unique=True, verbose_name="Email")
    telephone = models.CharField(max_length=20, blank=True, null=True, verbose_name="Téléphone")
    date_embauche = models.DateField(verbose_name="Date d'embauche")
    poste = models.ForeignKey(Poste, on_delete=models.SET_NULL, null=True, related_name='employes', verbose_name="Poste")
    salaire = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Salaire")

    def __str__(self):
        return f"{self.prenom} {self.nom}"

    class Meta:
        verbose_name = "Employé"
