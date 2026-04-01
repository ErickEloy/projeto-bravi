from django.urls import path

from . import views

urlpatterns = [
    path("integrations/tips/", views.ProductivityTipView.as_view(), name="productivity-tip"),
]
