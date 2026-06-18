import os

files = {
    'templates/billboards/list.html': '''{% extends 'base.html' %}
{% block title %}Browse Billboards{% endblock %}
{% block content %}
<h2 class="mb-4">Browse Billboards</h2>

<div class="card mb-4 shadow-sm">
    <div class="card-body">
        <form method="GET" class="row g-3">
            <div class="col-md-3">
                <label class="form-label">City</label>
                <select name="city" class="form-select">
                    <option value="">All Cities</option>
                    {% for city in locations %}
                        <option value="{{ city }}" {% if selected_city == city %}selected{% endif %}>{{ city }}</option>
                    {% endfor %}
                </select>
            </div>
            <div class="col-md-3">
                <label class="form-label">Size</label>
                <select name="size" class="form-select">
                    <option value="">All Sizes</option>
                    <option value="small"  {% if selected_size == "small"  %}selected{% endif %}>Small  - 10x5 ft</option>
                    <option value="medium" {% if selected_size == "medium" %}selected{% endif %}>Medium - 20x10 ft</option>
                    <option value="large"  {% if selected_size == "large"  %}selected{% endif %}>Large  - 40x20 ft</option>
                    <option value="extra"  {% if selected_size == "extra"  %}selected{% endif %}>Extra Large - 60x30 ft</option>
                </select>
            </div>
            <div class="col-md-3">
                <label class="form-label">Max Price (per month)</label>
                <input type="number" name="max_price" class="form-control" placeholder="e.g. 50000" value="{{ selected_price }}">
            </div>
            <div class="col-md-3 d-flex align-items-end gap-2">
                <button type="submit" class="btn btn-primary w-100">Filter</button>
                <a href="/billboards/" class="btn btn-outline-secondary w-100">Reset</a>
            </div>
        </form>
    </div>
</div>

{% if billboards %}
<div class="row row-cols-1 row-cols-md-3 g-4">
    {% for bb in billboards %}
    <div class="col">
        <div class="card h-100 shadow-sm">
            {% if bb.image %}
                <img src="{{ bb.image.url }}" class="card-img-top" style="height:200px; object-fit:cover;">
            {% else %}
                <div class="bg-secondary text-white d-flex align-items-center justify-content-center" style="height:200px;">
                    <i class="bi bi-image fs-1"></i>
                </div>
            {% endif %}
            <div class="card-body">
                <h5 class="card-title">{{ bb.title }}</h5>
                <p class="text-muted mb-1"><i class="bi bi-geo-alt"></i> {{ bb.location }}</p>
                <p class="mb-1"><strong>Size:</strong> {{ bb.get_size_display }}</p>
                <p class="mb-0">
                    <strong class="text-success fs-5">Rs. {{ bb.price }}</strong>
                    <small class="text-muted">/ month</small>
                </p>
            </div>
            <div class="card-footer">
                <a href="/billboards/{{ bb.pk }}/" class="btn btn-primary w-100">View & Book</a>
            </div>
        </div>
    </div>
    {% endfor %}
</div>
{% else %}
<div class="text-center py-5">
    <i class="bi bi-search fs-1 text-muted"></i>
    <p class="mt-3 text-muted">No billboards found. Try changing the filters.</p>
</div>
{% endif %}
{% endblock %}''',

    'templates/billboards/detail.html': '''{% extends 'base.html' %}
{% block title %}{{ billboard.title }}{% endblock %}
{% block content %}
<div class="row">
    <div class="col-md-7">
        {% if billboard.image %}
            <img src="{{ billboard.image.url }}" class="img-fluid rounded shadow" style="max-height:420px; width:100%; object-fit:cover;">
        {% else %}
            <div class="bg-secondary rounded d-flex align-items-center justify-content-center text-white" style="height:420px;">
                <i class="bi bi-image fs-1"></i>
            </div>
        {% endif %}
    </div>
    <div class="col-md-5">
        <h2>{{ billboard.title }}</h2>
        <p class="text-muted"><i class="bi bi-geo-alt-fill"></i> {{ billboard.location }}</p>
        <table class="table table-bordered mt-3">
            <tr><th>Size</th><td>{{ billboard.get_size_display }}</td></tr>
            <tr><th>Facing</th><td>{{ billboard.facing|default:"Not specified" }}</td></tr>
            <tr><th>Status</th><td><span class="badge bg-success">{{ billboard.get_status_display }}</span></td></tr>
            <tr><th>Price</th><td class="text-success fw-bold fs-5">Rs. {{ billboard.price }} / month</td></tr>
        </table>
        {% if billboard.description %}
            <p class="mt-2">{{ billboard.description }}</p>
        {% endif %}
        {% if user.is_authenticated %}
            {% if billboard.status == "available" %}
                <a href="/bookings/create/{{ billboard.pk }}/" class="btn btn-success btn-lg w-100 mt-3">
                    <i class="bi bi-calendar-check"></i> Book This Billboard
                </a>
            {% else %}
                <button class="btn btn-secondary btn-lg w-100 mt-3" disabled>Not Available</button>
            {% endif %}
        {% else %}
            <a href="/accounts/login/" class="btn btn-primary btn-lg w-100 mt-3">Login to Book</a>
        {% endif %}
    </div>
</div>
{% endblock %}''',
}

for filepath, content in files.items():
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w') as f:
        f.write(content)
    print(f'Created: {filepath}')

print('All templates created!')