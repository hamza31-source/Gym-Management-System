from django.urls import include, path

urlpatterns = [
    path("", include("gym.urls")),
]
