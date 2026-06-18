from django.urls import path
from . import views

app_name = "billboards"

urlpatterns = [
    path("",             views.billboard_list,   name="list"),
    path("<int:pk>/",    views.billboard_detail, name="detail"),
    path("submit/",      views.submit_billboard, name="submit"),
    path("my-submissions/", views.my_submissions, name="my_submissions"),
]
