from django.shortcuts import render
from rest_framework import status,generics
from rest_framework.response import Response
from .models import NoteModel
from .serializers import NoteModelSerializers
import math
from datetime import datetime

class Notes(generics.GenericAPIView):
    serializer_class = NoteModelSerializers
    queryset = NoteModel.objects.all()
    
    def get(self, request):#Read/GET
        page_num = int(request.GET.get('page', 1))
        limit_num = int(request.GET.get('limit', 10))
        start_num = (page_num-1)*limit_num
        end_num = limit_num*page_num
        search_param = request.GET.get('search')
        notes = NoteModel.objects.all()
        total_notes = notes.count()
        
        if search_param:
            notes = notes.filter(title__icontains=search_param)
        serializer = self.serializer_class(notes[start_num:end_num], many = True)
        return Response({
            'status':'success',
            'total':total_notes,
            'page':page_num,
            'last_page':math.ceil(total_notes/limit_num),
            'notes':serializer.data
        })
    def post(self, request):#create/POST
        serializer = self.serializer_class(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                "status":"success",
                'data':{'note':serializer.data}
            }, status=status.HTTP_201_CREATED)   
        else:
            return Response({
                'status':'fail',
                'message':serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
class NoteDetail(generics.GenericAPIView):
    queryset = NoteModel.objects.all()
    serializer_class = NoteModelSerializers
    
    def get_note(self, pk):
        try:
            return NoteModel.objects.get(pk=pk)
        except:
            return None
    def get(self, request, pk):
        note = self.get_note(pk=pk)
        if note==None:
            return Response({
                'status':'fail',
                'message':f"Note with ID: {pk} is not found"
            }, status=status.HTTP_404_NOT_FOUND)
        serializer = self.serializer_class(note)
        return Response({
            'status':'success',
            'data':{'note':serializer.data}
        })
    def patch(self, request, pk):#Update/PATCH
        note = self.get_note(pk=pk)
        if note==None:
            return Response({
                'status':'fail',
                'message':f"Note with ID: {pk} is not found"
            }, status=status.HTTP_404_NOT_FOUND)
            
        serializer = self.serializer_class(note, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.validated_data['updatedAt'] = datetime.now()
            serializer.save()
            return Response({
                'status':'success',
                'data':{'note':serializer.data}
            })
        else:
            return Response({
                'status':'fail',
                'message':serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, pk):
        note = self.get_note(pk=pk)
        if note==None:
            return Response({
                'status':'fail',
                'message':f"Note with ID: {pk} is not found"
            }, status=status.HTTP_404_NOT_FOUND)
        note.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
 


    