from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, UpdateView, DeleteView
from django.contrib.auth.models import User, Group
from django.core.exceptions import PermissionDenied
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth import login, logout
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.views.generic.edit import FormView

# Importamos tus formularios (el de Login y el nuevo de AsignarRol)
from .forms import FormularioLogin, AsignarRolForm

class SoloAdminMixin(UserPassesTestMixin):
    """Garantiza que solo tú (Superusuario) accedas a la gestión de usuarios y roles"""
    def test_func(self):
        return self.request.user.is_superuser


class Login(FormView):
    template_name = 'login.html'
    form_class = FormularioLogin
    success_url = reverse_lazy('index')

    def form_valid(self, form):
        login(self.request, form.get_user())
        return super().form_valid(form)


def LogoutUsuario(request):
    logout(request)
    return HttpResponseRedirect('/accounts/login/')


def registro(request):
    """Registro básico: Por defecto asigna el rol Lector al crearse"""
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')

        if password != password2:
            messages.error(request, 'Las contraseñas no coinciden')
            return redirect('accounts:registro')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'El usuario ya existe')
            return redirect('accounts:registro')

        usuario = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        # Al registrarse en la web, va directamente como 'Lector' sin preguntar
        nombre_grupo = 'Lector'
        try:
            grupo = Group.objects.get(name=nombre_grupo)
            usuario.groups.add(grupo)
        except Group.DoesNotExist:
            messages.warning(request, f'No existe el grupo {nombre_grupo}')

        messages.success(request, f'Usuario creado con éxito.')
        return redirect('accounts:login')

    return render(request, 'accounts/registro.html')


# ── Vistas de Administración (Protegidas con tu SoloAdminMixin) ────────────────

class ListarUsuarios(SoloAdminMixin, ListView):
    model = User
    template_name = 'accounts/listar_usuarios.html'
    context_object_name = 'object_list'

    def get_queryset(self):
        # Trae todos los usuarios optimizando la consulta de sus grupos
        return User.objects.prefetch_related('groups').all()


class EditarUsuario(SoloAdminMixin, UpdateView):
    model = User
    form_class = AsignarRolForm # Usamos el formulario del Paso 1 que hereda de ModelForm
    template_name = 'accounts/editar_usuario.html'
    success_url = reverse_lazy('accounts:listar_usuarios')

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # Le aplicamos los estilos de Bootstrap al campo grupo del formulario
        form.fields['grupo'].widget.attrs.update({'class': 'form-control'})
        return form


class EliminarUsuario(SoloAdminMixin, DeleteView):
    model = User
    template_name = 'accounts/eliminar_usuario.html'
    success_url = reverse_lazy('accounts:listar_usuarios')