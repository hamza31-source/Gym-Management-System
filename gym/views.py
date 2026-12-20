from io import BytesIO

from django.contrib import messages
from django.db import DatabaseError, transaction
from django.db.models import Avg, Count, Max, Min, ProtectedError, Sum
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from django.views.generic import (
    CreateView,
    DeleteView,
    ListView,
    TemplateView,
    UpdateView,
)

from .forms import (
    GymRegistrationForm,
    MemberForm,
    MembershipForm,
    PaymentForm,
    TrainerForm,
)
from .models import Member, Membership, Payment, Trainer


# ---------------------------------------------------------------------------
# Home: Gym Registration Form ("Save All Data")
# ---------------------------------------------------------------------------
def home(request):
    if request.method == "POST":
        form = GymRegistrationForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data
            try:
                # All steps are saved together: if any step fails, everything is rolled back.
                with transaction.atomic():
                    membership = Membership.objects.create(
                        plan_name=d["plan_name"],
                        duration=d["duration"],
                        price=d["price"],
                    )
                    trainer = Trainer.objects.create(
                        trainer_name=d["trainer_name"],
                        phone=d["trainer_phone"],
                        specialization=d["specialization"],
                    )
                    member = Member.objects.create(
                        member_name=d["member_name"],
                        father_name=d["father_name"],
                        gender=d["gender"],
                        age=d["age"],
                        phone=d["member_phone"],
                        address=d["address"],
                        membership=membership,  # Foreign Key
                        trainer=trainer,        # Foreign Key
                    )
                    Payment.objects.create(
                        member=member,          # Foreign Key
                        payment_date=d["payment_date"],
                        amount=d["amount"],
                        payment_method=d["payment_method"],
                    )
            except DatabaseError:
                messages.error(request, "The data could not be saved. Please try again.")
            else:
                messages.success(
                    request,
                    f"Registration complete: membership, trainer and payment for {member.member_name} were saved.",
                )
                return redirect("home")
    else:
        form = GymRegistrationForm()
    return render(request, "gym/home.html", {"form": form})


# ---------------------------------------------------------------------------
# Generic CRUD building blocks
# ---------------------------------------------------------------------------
def _resolve(obj, path):
    """Resolve a dotted path such as 'member.member_name' on an object."""
    for part in path.split("."):
        obj = getattr(obj, part)
    return obj


class EntityListView(ListView):
    template_name = "gym/list.html"
    title = ""
    entity_name = ""
    columns = []              # [(header, "field" or "fk.field"), ...]
    related_fields = []      # FK names for select_related
    create_url_name = ""
    edit_url_name = ""
    delete_url_name = ""
    receipt_url_name = ""     # optional extra per-row link (used by Payment)
    context_object_name = "objects"

    def get_queryset(self):
        qs = super().get_queryset()
        if self.related_fields:
            qs = qs.select_related(*self.related_fields)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        rows = [
            {
                "pk": obj.pk,
                "cells": [_resolve(obj, path) for _, path in self.columns],
            }
            for obj in ctx["object_list"]
        ]
        ctx.update(
            title=self.title,
            entity_name=self.entity_name,
            headers=[header for header, _ in self.columns],
            rows=rows,
            colspan=len(self.columns) + 1,
            create_url_name=self.create_url_name,
            edit_url_name=self.edit_url_name,
            delete_url_name=self.delete_url_name,
            receipt_url_name=self.receipt_url_name,
        )
        return ctx


class EntityFormMixin:
    template_name = "gym/form.html"
    list_url_name = ""
    entity_name = ""
    action = ""        # "Add" or "Update"
    action_past = ""   # "added" or "updated"

    def get_success_url(self):
        return reverse(self.list_url_name)

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"{self.entity_name} {self.action_past} successfully.")
        return response

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(
            title=f"{self.action} {self.entity_name}",
            list_url=reverse(self.list_url_name),
        )
        return ctx


class EntityDeleteView(DeleteView):
    template_name = "gym/confirm_delete.html"
    list_url_name = ""
    entity_name = ""

    def get_success_url(self):
        return reverse(self.list_url_name)

    def form_valid(self, form):
        success_url = self.get_success_url()
        try:
            with transaction.atomic():
                self.object.delete()
        except ProtectedError:
            # PROTECT: related records (members/payments) still reference this row
            messages.error(
                self.request,
                f"This {self.entity_name.lower()} cannot be deleted because related records are linked to it.",
            )
            return redirect(success_url)
        messages.success(self.request, f"{self.entity_name} deleted successfully.")
        return redirect(success_url)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(
            title=f"Delete {self.entity_name}",
            list_url=reverse(self.list_url_name),
        )
        return ctx


# ---------------------------------------------------------------------------
# Membership
# ---------------------------------------------------------------------------
class MembershipListView(EntityListView):
    model = Membership
    title = "Membership Plans"
    entity_name = "Membership"
    columns = [
        ("ID", "membership_id"),
        ("Plan Name", "plan_name"),
        ("Duration (months)", "duration"),
        ("Price", "price"),
    ]
    create_url_name = "membership_create"
    edit_url_name = "membership_update"
    delete_url_name = "membership_delete"


class MembershipCreateView(EntityFormMixin, CreateView):
    model = Membership
    form_class = MembershipForm
    list_url_name = "membership_list"
    entity_name = "Membership"
    action = "Add"
    action_past = "added"


class MembershipUpdateView(EntityFormMixin, UpdateView):
    model = Membership
    form_class = MembershipForm
    list_url_name = "membership_list"
    entity_name = "Membership"
    action = "Update"
    action_past = "updated"


class MembershipDeleteView(EntityDeleteView):
    model = Membership
    list_url_name = "membership_list"
    entity_name = "Membership"


# ---------------------------------------------------------------------------
# Trainer
# ---------------------------------------------------------------------------
class TrainerListView(EntityListView):
    model = Trainer
    title = "Trainers"
    entity_name = "Trainer"
    columns = [
        ("ID", "trainer_id"),
        ("Trainer Name", "trainer_name"),
        ("Phone", "phone"),
        ("Specialization", "specialization"),
    ]
    create_url_name = "trainer_create"
    edit_url_name = "trainer_update"
    delete_url_name = "trainer_delete"


class TrainerCreateView(EntityFormMixin, CreateView):
    model = Trainer
    form_class = TrainerForm
    list_url_name = "trainer_list"
    entity_name = "Trainer"
    action = "Add"
    action_past = "added"


class TrainerUpdateView(EntityFormMixin, UpdateView):
    model = Trainer
    form_class = TrainerForm
    list_url_name = "trainer_list"
    entity_name = "Trainer"
    action = "Update"
    action_past = "updated"


class TrainerDeleteView(EntityDeleteView):
    model = Trainer
    list_url_name = "trainer_list"
    entity_name = "Trainer"


# ---------------------------------------------------------------------------
# Member
# ---------------------------------------------------------------------------
class MemberListView(EntityListView):
    model = Member
    title = "Members"
    entity_name = "Member"
    columns = [
        ("ID", "member_id"),
        ("Member Name", "member_name"),
        ("Father Name", "father_name"),
        ("Gender", "gender"),
        ("Age", "age"),
        ("Phone", "phone"),
        ("Membership", "membership.plan_name"),
        ("Trainer", "trainer.trainer_name"),
    ]
    related_fields = ["membership", "trainer"]
    create_url_name = "member_create"
    edit_url_name = "member_update"
    delete_url_name = "member_delete"


class MemberCreateView(EntityFormMixin, CreateView):
    model = Member
    form_class = MemberForm
    list_url_name = "member_list"
    entity_name = "Member"
    action = "Add"
    action_past = "added"


class MemberUpdateView(EntityFormMixin, UpdateView):
    model = Member
    form_class = MemberForm
    list_url_name = "member_list"
    entity_name = "Member"
    action = "Update"
    action_past = "updated"


class MemberDeleteView(EntityDeleteView):
    model = Member
    list_url_name = "member_list"
    entity_name = "Member"


# ---------------------------------------------------------------------------
# Payment
# ---------------------------------------------------------------------------
class PaymentListView(EntityListView):
    model = Payment
    title = "Payments"
    entity_name = "Payment"
    columns = [
        ("ID", "payment_id"),
        ("Member", "member.member_name"),
        ("Payment Date", "payment_date"),
        ("Amount", "amount"),
        ("Method", "payment_method"),
    ]
    related_fields = ["member"]
    create_url_name = "payment_create"
    edit_url_name = "payment_update"
    delete_url_name = "payment_delete"
    receipt_url_name = "payment_receipt"


class PaymentCreateView(EntityFormMixin, CreateView):
    model = Payment
    form_class = PaymentForm
    list_url_name = "payment_list"
    entity_name = "Payment"
    action = "Add"
    action_past = "added"


class PaymentUpdateView(EntityFormMixin, UpdateView):
    model = Payment
    form_class = PaymentForm
    list_url_name = "payment_list"
    entity_name = "Payment"
    action = "Update"
    action_past = "updated"


class PaymentDeleteView(EntityDeleteView):
    model = Payment
    list_url_name = "payment_list"
    entity_name = "Payment"


# ---------------------------------------------------------------------------
# Join Report: combined report across multiple tables, plus aggregations
# ---------------------------------------------------------------------------
def join_report(request):
    # Member -> Membership and Member -> Trainer (joined through the ORM), Member -> Payment (LEFT)
    members = (
        Member.objects.select_related("membership", "trainer")
        .annotate(
            total_paid=Sum("payments__amount"),
            payment_count=Count("payments"),
        )
        .order_by("member_name")
    )

    # GROUP BY membership + HAVING (only plans that have at least one member)
    membership_summary = (
        Membership.objects.annotate(
            member_count=Count("members", distinct=True),
            revenue=Sum("members__payments__amount"),
        )
        .filter(member_count__gt=0)
        .order_by("-revenue")
    )

    # Aggregate functions: SUM, AVG, MIN, MAX, COUNT, COUNT(DISTINCT)
    stats = Payment.objects.aggregate(
        total_payments=Sum("amount"),
        average_payment=Avg("amount"),
        lowest_payment=Min("amount"),
        highest_payment=Max("amount"),
        payment_count=Count("payment_id"),
        unique_paying_members=Count("member", distinct=True),
    )
    stats["total_members"] = Member.objects.count()

    return render(
        request,
        "gym/join_report.html",
        {
            "members": members,
            "membership_summary": membership_summary,
            "stats": stats,
        },
    )


class NormalizationView(TemplateView):
    template_name = "gym/normalization.html"


# ---------------------------------------------------------------------------
# Payment receipt: printable HTML page and downloadable PDF
# ---------------------------------------------------------------------------
def _receipt_context(pk):
    payment = get_object_or_404(
        Payment.objects.select_related("member__membership", "member__trainer"),
        pk=pk,
    )
    member = payment.member
    total_paid = Payment.objects.filter(member=member).aggregate(total=Sum("amount"))["total"]
    return {
        "payment": payment,
        "member": member,
        "membership": member.membership,
        "trainer": member.trainer,
        "total_paid": total_paid,
    }


def payment_receipt(request, pk):
    return render(request, "gym/receipt.html", _receipt_context(pk))


def payment_receipt_pdf(request, pk):
    ctx = _receipt_context(pk)
    payment, member = ctx["payment"], ctx["member"]
    membership, trainer = ctx["membership"], ctx["trainer"]

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    left = 25 * mm
    right = width - 25 * mm
    y = height - 25 * mm

    def line(label, value, y_pos):
        pdf.setFont("Helvetica-Bold", 10)
        pdf.drawString(left, y_pos, label)
        pdf.setFont("Helvetica", 10)
        pdf.drawString(left + 55 * mm, y_pos, str(value))

    pdf.setFillColor(colors.HexColor("#14213D"))
    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(left, y, "Gym Management System")
    pdf.setFont("Helvetica", 12)
    pdf.drawString(left, y - 8 * mm, f"Payment Receipt #{payment.pk}")
    pdf.setStrokeColor(colors.HexColor("#FCA311"))
    pdf.setLineWidth(2)
    pdf.line(left, y - 12 * mm, right, y - 12 * mm)

    pdf.setFillColor(colors.black)
    y -= 24 * mm
    rows = [
        ("Payment date", payment.payment_date.strftime("%d %b %Y")),
        ("Payment method", payment.get_payment_method_display()),
        ("Amount paid", f"{payment.amount:,.2f}"),
        ("Total paid by member", f"{ctx['total_paid']:,.2f}"),
    ]
    for label, value in rows:
        line(label, value, y)
        y -= 7 * mm

    y -= 6 * mm
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(left, y, "Member")
    y -= 7 * mm
    for label, value in [
        ("Name", member.member_name),
        ("Father name", member.father_name),
        ("Phone", member.phone),
        ("Address", member.address),
    ]:
        line(label, value, y)
        y -= 7 * mm

    y -= 6 * mm
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(left, y, "Membership and trainer")
    y -= 7 * mm
    for label, value in [
        ("Plan", membership.plan_name),
        ("Duration", f"{membership.duration} month(s)"),
        ("Plan price", f"{membership.price:,.2f}"),
        ("Trainer", f"{trainer.trainer_name} ({trainer.specialization})"),
    ]:
        line(label, value, y)
        y -= 7 * mm

    pdf.setFont("Helvetica-Oblique", 9)
    pdf.setFillColor(colors.grey)
    pdf.drawString(left, 20 * mm, "Thank you for your payment.")
    pdf.showPage()
    pdf.save()

    buffer.seek(0)
    return FileResponse(
        buffer,
        as_attachment=True,
        filename=f"receipt_{payment.pk}.pdf",
        content_type="application/pdf",
    )
