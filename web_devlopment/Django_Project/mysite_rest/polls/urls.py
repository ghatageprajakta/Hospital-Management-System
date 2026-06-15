from django.urls import path
from .views import QuestionSet, ChoiceSet
from rest_framework.routers import DefaultRouter
 
router = DefaultRouter()
router.register("questions", QuestionSet, basename='question')
router.register('choice', ChoiceSet, basename='choice')
 
urlpatterns = router.urls
