import os

files = {
    'templates/bookings/create.html': '''{% extends 'base.html' %}
{% block title %}Book Billboard{% endblock %}
{% block content %}

<div class="row">
    <!-- Left: Billboard summary -->
    <div class="col-md-4">
        <div class="card shadow-sm mb-4">
            <div class="card-body">
                <h5 class="card-title">{{ billboard.title }}</h5>
                <p class="text-muted"><i class="bi bi-geo-alt"></i> {{ billboard.location }}</p>
                <p><strong>Size:</strong> {{ billboard.get_size_display }}</p>
                <p><strong>Price:</strong> <span class="text-success fw-bold">Rs. {{ billboard.price }} / month</span></p>
            </div>
        </div>
    </div>

    <!-- Right: Booking form -->
    <div class="col-md-8">
        <div class="card shadow">
            <div class="card-body p-4">
                <h4 class="mb-4">Complete Your Booking</h4>
                <form method="POST" enctype="multipart/form-data">
                    {% csrf_token %}

                    <!-- Duration -->
                    <div class="mb-4">
                        <label class="form-label fw-bold">Duration (months)</label>
                        <select name="duration" class="form-select" id="durationSelect">
                            <option value="1">1 Month</option>
                            <option value="2">2 Months</option>
                            <option value="3">3 Months</option>
                            <option value="6">6 Months</option>
                            <option value="12">12 Months</option>
                        </select>
                        <p class="mt-2 text-muted">Total: <strong class="text-success" id="totalPrice">Rs. {{ billboard.price }}</strong></p>
                    </div>

                    <!-- Ad type selection -->
                    <div class="mb-4">
                        <label class="form-label fw-bold">Advertisement Type</label>
                        <div class="row g-3">
                            <div class="col-md-6">
                                <div class="card border-primary h-100" style="cursor:pointer" onclick="selectAdType('upload')">
                                    <div class="card-body text-center">
                                        <i class="bi bi-cloud-upload fs-1 text-primary"></i>
                                        <h6 class="mt-2">Upload Ready File</h6>
                                        <small class="text-muted">Upload your designed ad image</small>
                                    </div>
                                </div>
                            </div>
                            <div class="col-md-6">
                                <div class="card h-100" style="cursor:pointer" onclick="selectAdType('custom')">
                                    <div class="card-body text-center">
                                        <i class="bi bi-pencil-square fs-1 text-success"></i>
                                        <h6 class="mt-2">Custom Text Design</h6>
                                        <small class="text-muted">We design it for you</small>
                                    </div>
                                </div>
                            </div>
                        </div>
                        <input type="hidden" name="ad_type" id="adTypeInput" value="">
                    </div>

                    <!-- Upload section -->
                    <div id="uploadSection" class="mb-4" style="display:none">
                        <label class="form-label fw-bold">Upload Your Ad Image</label>
                        <input type="file" name="ad_file" class="form-control" accept="image/*">
                        <small class="text-muted">Supported: JPG, PNG. Recommended size matches billboard dimensions.</small>
                    </div>

                    <!-- Custom text section -->
                    <div id="customSection" class="mb-4" style="display:none">
                        <label class="form-label fw-bold">Main Text / Business Name</label>
                        <input type="text" name="ad_text" class="form-control mb-3" placeholder="e.g. Lohith Enterprises">
                        <label class="form-label fw-bold">Tagline</label>
                        <input type="text" name="ad_tagline" class="form-control" placeholder="e.g. Quality you can trust">
                    </div>

                    <button type="submit" class="btn btn-success btn-lg w-100" id="submitBtn" disabled>
                        <i class="bi bi-credit-card"></i> Proceed to Payment
                    </button>
                </form>
            </div>
        </div>
    </div>
</div>

<script>
const price = {{ billboard.price }};

document.getElementById('durationSelect').addEventListener('change', function() {
    const months = parseInt(this.value);
    document.getElementById('totalPrice').textContent = 'Rs. ' + (price * months).toLocaleString();
});

function selectAdType(type) {
    document.getElementById('adTypeInput').value = type;
    document.getElementById('uploadSection').style.display = type === 'upload' ? 'block' : 'none';
    document.getElementById('customSection').style.display = type === 'custom' ? 'block' : 'none';
    document.getElementById('submitBtn').disabled = false;

    document.querySelectorAll('.card').forEach(c => c.classList.remove('border-primary', 'border-success'));
    if (type === 'upload') {
        document.querySelectorAll('.card')[0].classList.add('border-primary');
    } else {
        document.querySelectorAll('.card')[1].classList.add('border-success');
    }
}
</script>
{% endblock %}''',

    'templates/bookings/my_bookings.html': '''{% extends 'base.html' %}
{% block title %}My Bookings{% endblock %}
{% block content %}
<h2 class="mb-4">My Bookings</h2>

{% if bookings %}
<div class="table-responsive">
    <table class="table table-bordered table-hover">
        <thead class="table-dark">
            <tr>
                <th>#</th>
                <th>Billboard</th>
                <th>Location</th>
                <th>Duration</th>
                <th>Total Price</th>
                <th>Status</th>
                <th>Date</th>
                <th>Action</th>
            </tr>
        </thead>
        <tbody>
            {% for booking in bookings %}
            <tr>
                <td>{{ booking.pk }}</td>
                <td>{{ booking.billboard.title }}</td>
                <td>{{ booking.billboard.location }}</td>
                <td>{{ booking.duration }} month(s)</td>
                <td>Rs. {{ booking.total_price }}</td>
                <td>
                    {% if booking.status == "confirmed" %}
                        <span class="badge bg-success">{{ booking.get_status_display }}</span>
                    {% elif booking.status == "pending" %}
                        <span class="badge bg-warning text-dark">{{ booking.get_status_display }}</span>
                    {% elif booking.status == "live" %}
                        <span class="badge bg-primary">{{ booking.get_status_display }}</span>
                    {% else %}
                        <span class="badge bg-secondary">{{ booking.get_status_display }}</span>
                    {% endif %}
                </td>
                <td>{{ booking.created_at|date:"d M Y" }}</td>
                <td>
                    <a href="/bookings/detail/{{ booking.pk }}/" class="btn btn-sm btn-outline-primary">View</a>
                </td>
            </tr>
            {% endfor %}
        </tbody>
    </table>
</div>
{% else %}
<div class="text-center py-5">
    <i class="bi bi-calendar-x fs-1 text-muted"></i>
    <p class="mt-3 text-muted">No bookings yet.</p>
    <a href="/billboards/" class="btn btn-primary">Browse Billboards</a>
</div>
{% endif %}
{% endblock %}''',

    'templates/bookings/detail.html': '''{% extends 'base.html' %}
{% block title %}Booking #{{ booking.pk }}{% endblock %}
{% block content %}
<div class="row justify-content-center">
    <div class="col-md-8">
        <div class="card shadow">
            <div class="card-body p-4">
                <h4 class="mb-4">Booking #{{ booking.pk }}</h4>
                <table class="table table-bordered">
                    <tr><th>Billboard</th><td>{{ booking.billboard.title }}</td></tr>
                    <tr><th>Location</th><td>{{ booking.billboard.location }}</td></tr>
                    <tr><th>Size</th><td>{{ booking.billboard.get_size_display }}</td></tr>
                    <tr><th>Duration</th><td>{{ booking.duration }} month(s)</td></tr>
                    <tr><th>Total Price</th><td class="text-success fw-bold">Rs. {{ booking.total_price }}</td></tr>
                    <tr><th>Ad Type</th><td>{{ booking.get_ad_type_display }}</td></tr>
                    <tr><th>Status</th><td><span class="badge bg-success">{{ booking.get_status_display }}</span></td></tr>
                    <tr><th>Booked On</th><td>{{ booking.created_at|date:"d M Y" }}</td></tr>
                </table>
                {% if booking.ad_file %}
                    <h6>Your Ad:</h6>
                    <img src="{{ booking.ad_file.url }}" class="img-fluid rounded" style="max-height:300px;">
                {% endif %}
                {% if booking.ad_text %}
                    <h6 class="mt-3">Ad Text:</h6>
                    <p class="fw-bold fs-5">{{ booking.ad_text }}</p>
                    <p class="text-muted">{{ booking.ad_tagline }}</p>
                {% endif %}
                <a href="/bookings/" class="btn btn-outline-primary mt-3">Back to My Bookings</a>
            </div>
        </div>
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