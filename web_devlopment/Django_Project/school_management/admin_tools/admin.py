from django.contrib import admin
 
from .models import *
admin.site.register(Department)
admin.site.register(AcademicSession)
admin.site.register(Semester)
admin.site.register(SemesterCombination)
