from rest_framework import serializers
from apps.libro.models import Autor, Libro
from django.contrib.auth.models import User, Group


class AutorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Autor
        fields = ['id', 'nombre', 'apellidos', 'nacionalidad', 'descripcion', 'estado', 'fecha_creacion']
        read_only_fields = ['id', 'fecha_creacion']


class LibroSerializer(serializers.ModelSerializer):
    autores = AutorSerializer(source='autor_id', many=True, read_only=True)
    autor_id = serializers.PrimaryKeyRelatedField(
        queryset=Autor.objects.all(),
        many=True,
        write_only=True
    )

    class Meta:
        model = Libro
        fields = ['id', 'titulo', 'fecha_publicacion', 'autor_id', 'autores', 'estado', 'fecha_creacion']
        read_only_fields = ['id', 'fecha_creacion']

class UserSerializer(serializers.ModelSerializer):
    groups = serializers.SlugRelatedField(
        many=True,
        slug_field='name',
        queryset=Group.objects.all()
    )

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'is_active',
            'is_staff',
            'groups'
        ]