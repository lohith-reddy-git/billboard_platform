files = {
    'bookings/urls.py': """from django.urls import path\nfrom . import views\napp_name = 'bookings'\nurlpatterns = [\n    path('', views.my_bookings, name='my_bookings'),\n]\n""",
    'bookings/views.py': """from django.shortcuts import render\ndef my_bookings(request):\n    return render(request, 'bookings/my_bookings.html')\n""",
    'payments/urls.py': """from django.urls import path\nfrom . import views\napp_name = 'payments'\nurlpatterns = [\n    path('', views.payment_home, name='home'),\n]\n""",
    'payments/views.py': """from django.shortcuts import render\ndef payment_home(request):\n    return render(request, 'payments/home.html')\n""",
    'management/urls.py': """from django.urls import path\nfrom . import views\napp_name = 'management'\nurlpatterns = [\n    path('', views.dashboard, name='dashboard'),\n]\n""",
    'management/views.py': """from django.shortcuts import render\ndef dashboard(request):\n    return render(request, 'management/dashboard.html')\n""",
}

for filepath, content in files.items():
    with open(filepath, 'w') as f:
        f.write(content)
    print(f'Written: {filepath}')

print('All done!')