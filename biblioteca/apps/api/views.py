from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.libro.models import Autor, Libro
from .serializers import AutorSerializer, LibroSerializer, UserSerializer
from django.contrib.auth.models import User

class AutorViewSet(viewsets.ModelViewSet):
    serializer_class = AutorSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Autor.objects.all()

    def destroy(self, request, *args, **kwargs):
        autor = self.get_object()
        autor.estado = False
        autor.save()
        return Response({'mensaje': 'Autor desactivado correctamente.'}, status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'], url_path='activos')
    def activos(self, request):
        autores = Autor.objects.filter(estado=True)
        serializer = self.get_serializer(autores, many=True)
        return Response(serializer.data)

class LibroViewSet(viewsets.ModelViewSet):
    serializer_class = LibroSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Libro.objects.prefetch_related('autor_id').all()

    def destroy(self, request, *args, **kwargs):
        libro = self.get_object()
        libro.estado = False
        libro.save()
        return Response({'mensaje': 'Libro desactivado correctamente.'}, status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'], url_path='activos')
    def activos(self, request):
        """Retorna solo los libros con estado=True."""
        libros = Libro.objects.filter(estado=True).prefetch_related('autor_id')
        serializer = self.get_serializer(libros, many=True)
        return Response(serializer.data)
    
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().prefetch_related('groups')
    serializer_class = UserSerializer

    def get_queryset(self):
        queryset = User.objects.all().prefetch_related('groups')
        rol = self.request.query_params.get('rol')

        if rol:
            queryset = queryset.filter(groups__name=rol)

        return queryset
