from django.contrib.auth import views as auth_views
from django.urls import path
from clientes import views

urlpatterns = [
    path('new/', views.crear_cliente, name='create_cliente'),
    path('', views.cliente_list, name='cliente_list'),
    path('delete/<int:pk>/', views.delete_cliente, name='delete_cliente'),
    path('edit/<int:pk>/', views.update_cliente, name='update_cliente'),
    path('pdf/', views.generar_pdf_clientes, name='generar_pdf_clientes'),

    # Autenticación
    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='registration/login.html',
            redirect_authenticated_user=True,
        ),
        name='login',
    ),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register, name='register'),
]