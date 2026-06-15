from django.shortcuts import render
from .models import Question, Choice
from .serializers import QuestionSerializer, ChoiceSerializer
from rest_framework import viewsets
 
class QuestionSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer
    
class ChoiceSet(viewsets.ModelViewSet):
    queryset = Choice.objects.all()
    serializer_class = ChoiceSerializer
