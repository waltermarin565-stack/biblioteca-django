from django import forms
from django.contrib.auth.models import User, Group
from django.contrib.auth.forms import AuthenticationForm 

class FormularioLogin(AuthenticationForm): 
    def __init__(self, *args, **kwargs): 
        super(FormularioLogin, self).__init__(*args, **kwargs) 
        self.fields['username'].widget.attrs['class'] = 'form-control'  
        self.fields['username'].widget.attrs['placeholder'] = 'Nombre de Usuario' 
        self.fields['password'].widget.attrs['class'] = 'form-control' 
        self.fields['password'].widget.attrs['placeholder'] = 'Contraseña'  
        

class AsignarRolForm(forms.ModelForm):
    grupo = forms.ModelChoiceField(
        queryset=Group.objects.all(),
        required=True,
        empty_label="-- Selecciona un Rol / Grupo --",
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    class Meta:
        model = User
        fields = []

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.groups.exists():
            self.fields['grupo'].initial = self.instance.groups.first()

    def save(self, commit=True):
        usuario = super().save(commit=commit)
        grupo_seleccionado = self.cleaned_data['grupo']
        usuario.groups.clear()
        usuario.groups.add(grupo_seleccionado)
        return usuario