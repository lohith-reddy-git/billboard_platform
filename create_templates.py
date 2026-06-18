import os

templates = {
    'templates/base.html': '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Billboard Platform{% endblock %}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.10.0/font/bootstrap-icons.css" rel="stylesheet">
</head>
<body class="bg-light">
<nav class="navbar navbar-expand-lg navbar-dark bg-dark">
    <div class="container">
        <a class="navbar-brand fw-bold" href="/"><i class="bi bi-display"></i> BillboardHub</a>
        <div class="navbar-nav ms-auto">
            {% if user.is_authenticated %}
                <a class="nav-link" href="/billboards/">Billboards</a>
                <a class="nav-link" href="/bookings/">My Bookings</a>
                <a class="nav-link" href="/accounts/profile/">{{ user.first_name }}</a>
                <a class="nav-link" href="/accounts/logout/">Logout</a>
            {% else %}
                <a class="nav-link" href="/accounts/login/">Login</a>
                <a class="nav-link btn btn-primary text-white px-3 ms-2" href="/accounts/signup/">Sign Up</a>
            {% endif %}
        </div>
    </div>
</nav>
<div class="container mt-4">
    {% for message in messages %}
        <div class="alert alert-{{ message.tags }} alert-dismissible fade show">
            {{ message }}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    {% endfor %}
    {% block content %}{% endblock %}
</div>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>''',

    'templates/accounts/signup.html': '''{% extends 'base.html' %}
{% load crispy_forms_tags %}
{% block title %}Sign Up{% endblock %}
{% block content %}
<div class="row justify-content-center">
    <div class="col-md-6">
        <div class="card shadow">
            <div class="card-body p-4">
                <h3 class="card-title text-center mb-4"><i class="bi bi-person-plus"></i> Create Account</h3>
                <form method="POST">
                    {% csrf_token %}
                    {{ form|crispy }}
                    <button type="submit" class="btn btn-primary w-100 mt-3">Sign Up</button>
                </form>
                <p class="text-center mt-3">Already have an account? <a href="/accounts/login/">Login</a></p>
            </div>
        </div>
    </div>
</div>
{% endblock %}''',

    'templates/accounts/login.html': '''{% extends 'base.html' %}
{% block title %}Login{% endblock %}
{% block content %}
<div class="row justify-content-center">
    <div class="col-md-5">
        <div class="card shadow">
            <div class="card-body p-4">
                <h3 class="card-title text-center mb-4"><i class="bi bi-box-arrow-in-right"></i> Login</h3>
                <form method="POST">
                    {% csrf_token %}
                    <div class="mb-3">
                        <label class="form-label">Username</label>
                        <input type="text" name="username" class="form-control" required autofocus>
                    </div>
                    <div class="mb-3">
                        <label class="form-label">Password</label>
                        <input type="password" name="password" class="form-control" required>
                    </div>
                    <button type="submit" class="btn btn-primary w-100">Login</button>
                </form>
                <p class="text-center mt-3">No account? <a href="/accounts/signup/">Sign Up</a></p>
            </div>
        </div>
    </div>
</div>
{% endblock %}''',

    'templates/accounts/profile.html': '''{% extends 'base.html' %}
{% load crispy_forms_tags %}
{% block title %}Profile{% endblock %}
{% block content %}
<div class="row justify-content-center">
    <div class="col-md-6">
        <div class="card shadow">
            <div class="card-body p-4">
                <h3 class="text-center mb-4">My Profile</h3>
                <form method="POST" enctype="multipart/form-data">
                    {% csrf_token %}
                    {{ u_form|crispy }}
                    {{ p_form|crispy }}
                    <button type="submit" class="btn btn-primary w-100 mt-3">Update Profile</button>
                </form>
            </div>
        </div>
    </div>
</div>
{% endblock %}''',

    'templates/billboards/list.html': '''{% extends 'base.html' %}
{% block title %}Browse Billboards{% endblock %}
{% block content %}
<h2 class="mb-4">Browse Billboards</h2>
<div class="text-center py-5">
    <i class="bi bi-display fs-1 text-muted"></i>
    <p class="mt-3 text-muted">Billboards coming soon!</p>
</div>
{% endblock %}''',

    'templates/billboards/detail.html': '''{% extends 'base.html' %}
{% block title %}Billboard Detail{% endblock %}
{% block content %}
<h2>Billboard Detail</h2>
{% endblock %}''',

    'templates/bookings/my_bookings.html': '''{% extends 'base.html' %}
{% block title %}My Bookings{% endblock %}
{% block content %}
<h2>My Bookings</h2>
<p class="text-muted">No bookings yet.</p>
{% endblock %}''',

    'templates/payments/home.html': '''{% extends 'base.html' %}
{% block title %}Payments{% endblock %}
{% block content %}
<h2>Payments</h2>
{% endblock %}''',

    'templates/management/dashboard.html': '''{% extends 'base.html' %}
{% block title %}Management Dashboard{% endblock %}
{% block content %}
<h2>Management Dashboard</h2>
{% endblock %}''',
}

for filepath, content in templates.items():
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w') as f:
        f.write(content)
    print(f'Created: {filepath}')

print('All templates created!')