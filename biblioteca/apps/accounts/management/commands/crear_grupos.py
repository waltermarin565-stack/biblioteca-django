from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission


class Command(BaseCommand):
    help = 'Crea los grupos de usuarios para la biblioteca con soporte para categorías'

    def handle(self, *args, **kwargs):

        # ── ADMINISTRADOR
        # El admin sigue teniendo absolutamente todos los permisos del sistema
        admin, _ = Group.objects.get_or_create(name='Administrador')
        admin.permissions.set(Permission.objects.all())
        self.stdout.write(self.style.SUCCESS('✓ Grupo Administrador creado'))

        # ── BIBLIOTECARIO
        # Agregamos los permisos de categorías para que pueda gestionar el módulo de este Sprint 3
        bibliotecario, _ = Group.objects.get_or_create(name='Bibliotecario')
        permisos_bib = Permission.objects.filter(codename__in=[
            'add_autor', 'change_autor', 'view_autor', 'delete_autor',
            'add_libro', 'change_libro', 'view_libro', 'delete_libro',
            'add_categoria', 'change_categoria', 'view_categoria', 'delete_categoria', # <--- NUEVOS
        ])
        bibliotecario.permissions.set(permisos_bib)
        self.stdout.write(self.style.SUCCESS('✓ Grupo Bibliotecario creado y actualizado para Categorías'))

        # ── LECTOR
        # Al lector le agregamos el permiso de ver categorías para que tu nuevo buscador funcione bien
        lector, _ = Group.objects.get_or_create(name='Lector')
        permisos_lector = Permission.objects.filter(codename__in=[
            'view_autor',
            'view_libro',
            'view_categoria', # <--- NUEVO (Necesario para listar y buscar)
        ])
        lector.permissions.set(permisos_lector)
        self.stdout.write(self.style.SUCCESS('✓ Grupo Lector creado y actualizado para Categorías'))

        self.stdout.write(self.style.SUCCESS('\nGrupos y permisos actualizados correctamente para el Sprint 3.'))