from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),

    path("memberships/", views.MembershipListView.as_view(), name="membership_list"),
    path("memberships/add/", views.MembershipCreateView.as_view(), name="membership_create"),
    path("memberships/<int:pk>/edit/", views.MembershipUpdateView.as_view(), name="membership_update"),
    path("memberships/<int:pk>/delete/", views.MembershipDeleteView.as_view(), name="membership_delete"),

    path("trainers/", views.TrainerListView.as_view(), name="trainer_list"),
    path("trainers/add/", views.TrainerCreateView.as_view(), name="trainer_create"),
    path("trainers/<int:pk>/edit/", views.TrainerUpdateView.as_view(), name="trainer_update"),
    path("trainers/<int:pk>/delete/", views.TrainerDeleteView.as_view(), name="trainer_delete"),

    path("members/", views.MemberListView.as_view(), name="member_list"),
    path("members/add/", views.MemberCreateView.as_view(), name="member_create"),
    path("members/<int:pk>/edit/", views.MemberUpdateView.as_view(), name="member_update"),
    path("members/<int:pk>/delete/", views.MemberDeleteView.as_view(), name="member_delete"),

    path("payments/", views.PaymentListView.as_view(), name="payment_list"),
    path("payments/add/", views.PaymentCreateView.as_view(), name="payment_create"),
    path("payments/<int:pk>/edit/", views.PaymentUpdateView.as_view(), name="payment_update"),
    path("payments/<int:pk>/delete/", views.PaymentDeleteView.as_view(), name="payment_delete"),
    path("payments/<int:pk>/receipt/", views.payment_receipt, name="payment_receipt"),
    path("payments/<int:pk>/receipt/pdf/", views.payment_receipt_pdf, name="payment_receipt_pdf"),

    path("reports/join/", views.join_report, name="join_report"),
    path("normalization/", views.NormalizationView.as_view(), name="normalization"),
]
