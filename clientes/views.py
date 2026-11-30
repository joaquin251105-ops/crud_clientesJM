import datetime

from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from .forms import ClienteForm, RegistroForm
from .models import Cliente


@login_required
def crear_cliente(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente registrado correctamente.')
            return redirect('cliente_list')
    else:
        form = ClienteForm()
    return render(request, 'clientes/cliente_form.html', {'form': form})


@login_required
def cliente_list(request):
    query = request.GET.get("q")
    if query:
        clientes = Cliente.objects.filter(
            Q(nombre__icontains=query) | Q(apellidos__icontains=query)
        )
    else:
        clientes = Cliente.objects.all()
    return render(request, 'clientes/cliente_list.html', {'clientes': clientes})


@login_required
def delete_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        cliente.delete()
        messages.success(request, 'Cliente eliminado correctamente.')
        return redirect('cliente_list')
    return render(request, 'clientes/cliente_confirm_delete.html', {'cliente': cliente})


@login_required
def update_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente actualizado correctamente.')
            return redirect('cliente_list')
    else:
        form = ClienteForm(instance=cliente)
    return render(request, 'clientes/cliente_form.html', {'form': form, 'cliente': cliente})


def _dibujar_encabezado_pdf(pdf, width, height):
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, height - 45, "Lista de Clientes")

    encabezados = ["Nombre", "Apellidos", "Fecha de nac."]
    posiciones_x = [50, 230, 430]
    y = height - 80

    pdf.setFont("Helvetica-Bold", 11)
    for encabezado, x in zip(encabezados, posiciones_x):
        pdf.drawString(x, y, encabezado)

    y -= 8
    pdf.line(50, y, width - 50, y)
    return y - 20, posiciones_x


def _dibujar_pie_pdf(pdf, width):
    fecha_generacion = datetime.date.today().strftime("%d/%m/%Y")
    pdf.setFont("Helvetica", 9)
    pdf.drawString(50, 25, f"Fecha de generación: {fecha_generacion}")


@login_required
def generar_pdf_clientes(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="clientes.pdf"'

    pdf = canvas.Canvas(response, pagesize=letter)
    pdf.setTitle("Reporte de Clientes")

    width, height = letter
    y, posiciones_x = _dibujar_encabezado_pdf(pdf, width, height)
    _dibujar_pie_pdf(pdf, width)

    query = request.GET.get("q")
    if query:
        clientes = Cliente.objects.filter(
            Q(nombre__icontains=query) | Q(apellidos__icontains=query)
        )
    else:
        clientes = Cliente.objects.all()

    pdf.setFont("Helvetica", 11)

    for cliente in clientes:
        if y < 60:  # Evita pisar el pie de página y crea nueva hoja
            pdf.showPage()
            y, posiciones_x = _dibujar_encabezado_pdf(pdf, width, height)
            _dibujar_pie_pdf(pdf, width)
            pdf.setFont("Helvetica", 11)

        fecha_nac_str = cliente.fecha_nac.strftime("%d/%m/%Y") if cliente.fecha_nac else ""
        nombre = (cliente.nombre or "")[:24]
        apellidos = (cliente.apellidos or "")[:26]

        pdf.drawString(posiciones_x[0], y, nombre)
        pdf.drawString(posiciones_x[1], y, apellidos)
        pdf.drawString(posiciones_x[2], y, fecha_nac_str)
        y -= 18

    pdf.save()
    return response


@require_POST
def logout_view(request):
    logout(request)
    return redirect('login')


def register(request):
    if request.user.is_authenticated:
        return redirect('cliente_list')

    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cuenta creada correctamente. Ya puedes iniciar sesión.')
            return redirect('login')
    else:
        form = RegistroForm()

    return render(request, 'registration/register.html', {'form': form})