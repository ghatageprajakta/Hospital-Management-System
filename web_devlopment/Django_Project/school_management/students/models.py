from django.db import models
from admin_tools.models import Department, AcademicSession, Semester
 
class Student(models.Model):
    name=models.CharField(max_length=255)
    photo = models.ImageField(upload_to="students", default="studentavatar.jpg")
    date_of_birth = models.DateField(blank=True, null=True)
    roll=models.CharField(max_length=15, unique=True)
    registration_number = models.CharField(max_length=10, unique=True)
    department = models.ForeignKey(Department, on_delete = models.CASCADE)
 
    semester = models.ForeignKey(Semester, on_delete = models.CASCADE, default ="1st")
    ac_session = models.ForeignKey(AcademicSession, on_delete = models.CASCADE, blank=True, null=True)
    mobile = models.CharField(max_length=15, blank=True, null=True)
    guardian_mobile= models.CharField(max_length=15, blank=True, null=True)
    email = models.CharField(max_length=100, blank=True, null=True)
 
    def has_subjects(self):
        from results.models import SubjectCombination
        return SubjectCombination.objects.filter(semester=self.semester, department=self.department)
 
    def __str__(self):
        return f"{self.name} ({self.semester}) semester {self.department} department"
 
    class Meta:
        ordering = ['semester','roll','registration_number']
 