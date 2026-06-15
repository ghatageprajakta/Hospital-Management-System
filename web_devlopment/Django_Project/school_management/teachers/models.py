from django.db import models
 
class Designation(models.Model):
    title = models.CharField(max_length=255)
    created = models.DateTimeField(auto_now_add=True)
 
    def __str__(self):
        return self.title
    
class Topic(models.Model):
    name = models.CharField(max_length=255)
    created = models.DateTimeField(auto_now_add=True)
 
    def __str__(self):
        return self.name
 
class Teacher(models.Model):
    name = models.CharField(max_length=255)
    photo = models.ImageField(upload_to='teachers', default='teacheravatar.jpg')
    date_of_birth = models.DateField(blank=True, null=True)
    designation = models.ForeignKey(Designation, on_delete=models.CASCADE)
    experties = models.ManyToManyField(Topic, blank=True, related_name='expert_in')
    mobile = models.CharField(max_length=15, blank=True, null=True)
    email = models.CharField(max_length=255, blank=True, null=True)
    joining_date = models.DateField(auto_now_add=True)
    
    class Meta:
        ordering = ['-joining_date', 'name']
 
    def __str__(self):
        return f"{self.name}-({self.designation})"
