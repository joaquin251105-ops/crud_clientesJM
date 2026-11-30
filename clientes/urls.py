from django.contrib.auth import logout
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render


def logout_view(request):
    logout(request)
    return redirect('/clientes/login/')


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('/clientes/login/')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})