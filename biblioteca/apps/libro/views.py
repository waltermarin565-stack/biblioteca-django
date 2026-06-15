from django.contrib import messages
from django.shortcuts import redirect
from django.db.models import Q
from django.views.generic import TemplateView, ListView, UpdateView, CreateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.models import User
from django.urls import reverse_lazy
from django.core.exceptions import PermissionDenied
from .forms import AutorForm, LibroForm, CategoriaForm
from .models import Autor, Libro, Categoria

class GrupoRequeridoMixin(LoginRequiredMixin):
    login_url = '/accounts/login/'
    grupos_permitidos = []

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()

        if request.user.is_superuser:
            return super().dispatch(request, *args, **kwargs)

        user_groups = request.user.groups.values_list('name', flat=True)
        if not any(grupo in user_groups for grupo in self.grupos_permitidos):
            messages.error(request, "No tienes los permisos o el rol necesario para acceder a esta sección.")
            return redirect('libro:listar_libro')
            
        return super().dispatch(request, *args, **kwargs)


class Inicio(LoginRequiredMixin, TemplateView):
    template_name = 'index.html'
    login_url = '/accounts/login/'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            if request.user.groups.filter(name='Lector').exists():
                return redirect('libro:listar_libro')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_libros'] = Libro.objects.filter(estado=True).count()
        context['total_autores'] = Autor.objects.filter(estado=True).count()
        context['total_usuarios'] = User.objects.count()
        return context


# ── Autores ───────────────────────────────────────────────────────────────────

class ListadoAutor(GrupoRequeridoMixin, ListView):
    model = Autor
    template_name = 'libro/autor/listar_autor.html'
    context_object_name = 'autores'
    queryset = Autor.objects.filter(estado=True)


class CrearAutor(GrupoRequeridoMixin, PermissionRequiredMixin, CreateView):
    model = Autor
    form_class = AutorForm
    template_name = 'libro/autor/crear_autor.html'
    success_url = reverse_lazy('libro:listar_autor')
    permission_required = 'libro.add_autor'
    raise_exception = True


class ActualizarAutor(GrupoRequeridoMixin, PermissionRequiredMixin, UpdateView):
    model = Autor
    template_name = 'libro/autor/crear_autor.html'
    form_class = AutorForm
    success_url = reverse_lazy('libro:listar_autor')
    permission_required = 'libro.change_autor'
    raise_exception = True


class EliminarAutor(GrupoRequeridoMixin, PermissionRequiredMixin, DeleteView):
    model = Autor
    permission_required = 'libro.delete_autor'
    raise_exception = True

    def post(self, request, pk, *args, **kwargs):
        autor = self.get_object()
        autor.estado = False
        autor.save()
        return redirect('libro:listar_autor')

# ── Categorias ────────────────────────────────────────────────────────────────────
class ListadoCategoria(GrupoRequeridoMixin, ListView):
    model = Categoria
    template_name = 'libro/categoria/listar_categoria.html'
    context_object_name = 'categorias'

    def get_queryset(self):
        queryset = Categoria.objects.filter(estado=True)
        query = self.request.GET.get('q', '')
        if query:
            queryset = queryset.filter(nombre__icontains=query)
        return queryset


class CrearCategoria(GrupoRequeridoMixin, PermissionRequiredMixin, CreateView):
    model = Categoria
    form_class = CategoriaForm
    template_name = 'libro/categoria/crear_categoria.html'
    success_url = reverse_lazy('libro:listar_categoria')
    permission_required = 'libro.add_categoria'
    raise_exception = True


class ActualizarCategoria(GrupoRequeridoMixin, PermissionRequiredMixin, UpdateView):
    model = Categoria
    form_class = CategoriaForm
    template_name = 'libro/categoria/crear_categoria.html'
    success_url = reverse_lazy('libro:listar_categoria')
    permission_required = 'libro.change_categoria'
    raise_exception = True


class EliminarCategoria(GrupoRequeridoMixin, PermissionRequiredMixin, DeleteView):
    model = Categoria
    permission_required = 'libro.delete_categoria'
    raise_exception = True

    def post(self, request, pk, *args, **kwargs):
        categoria = self.get_object()
        categoria.estado = False
        categoria.save()
        return redirect('libro:listar_categoria')
    
# ── Libros ────────────────────────────────────────────────────────────────────
class ListadoLibro(GrupoRequeridoMixin, ListView):
    model = Libro
    template_name = 'libro/libro/listar_libro.html'
    context_object_name = 'libros'

    def get_queryset(self):
        queryset = Libro.objects.filter(estado=True)
        query = self.request.GET.get('q', '')      
        if query:
            queryset = queryset.filter(
                Q(titulo__icontains=query) |
                Q(autor_id__nombre__icontains=query) |     
                Q(autor_id__apellidos__icontains=query) |  
                Q(categorias__nombre__icontains=query)     
            ).distinct()
            
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '')
        return context


class CrearLibro(GrupoRequeridoMixin, PermissionRequiredMixin, CreateView):
    model = Libro
    form_class = LibroForm
    template_name = 'libro/libro/crear_libro.html'
    success_url = reverse_lazy('libro:listar_libro')
    permission_required = 'libro.add_libro'
    raise_exception = True


class ActualizarLibro(GrupoRequeridoMixin, PermissionRequiredMixin, UpdateView):
    model = Libro
    template_name = 'libro/libro/crear_libro.html'
    form_class = LibroForm
    success_url = reverse_lazy('libro:listar_libro')
    permission_required = 'libro.change_libro'
    raise_exception = True


class EliminarLibro(GrupoRequeridoMixin, PermissionRequiredMixin, DeleteView):
    model = Libro
    permission_required = 'libro.delete_libro'
    raise_exception = True

    def post(self, request, pk, *args, **kwargs):
        libro = self.get_object()
        libro.estado = False
        libro.save()
        return redirect('libro:listar_libro')