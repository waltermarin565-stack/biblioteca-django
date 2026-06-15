from django.urls import path
from .views import *

app_name = 'accounts'

urlpatterns = [
    path('registro_usuario/', registro, name='registro'),
    path('login/', Login.as_view(), name='login'),
    path('logout/', LogoutUsuario, name='logout'),

    # Rutas de administración protegidas
    path('listar_usuario/', ListarUsuarios.as_view(), name='listar_usuarios'),
    path('editar_usuario/<int:pk>/', EditarUsuario.as_view(), name='editar_usuario'),
    path('eliminar_usuario/<int:pk>/', EliminarUsuario.as_view(), name='eliminar_usuario'),
]