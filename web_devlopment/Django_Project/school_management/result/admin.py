from django.contrib import admin
from .models import SubjectCombination, Subject, Result
 
admin.site.register(Result)
admin.site.register(Subject)
admin.site.register(SubjectCombination)