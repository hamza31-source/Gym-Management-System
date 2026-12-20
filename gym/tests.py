from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.test import TestCase
from django.urls import reverse

from .forms import GymRegistrationForm
from .models import Member, Membership, Payment, Trainer


def registration_data(**overrides):
    data = {
        "plan_name": "Gold",
        "duration": 3,
        "price": "5000.00",
        "trainer_name": "Ali Raza",
        "trainer_phone": "03001234567",
        "specialization": "Weight Training",
        "member_name": "Ahmed Khan",
        "father_name": "Khan Sahib",
        "gender": "Male",
        "age": 25,
        "member_phone": "03219876543",
        "address": "Lahore",
        "payment_date": date(2026, 12, 1).isoformat(),
        "amount": "5000.00",
        "payment_method": "Cash",
    }
    data.update(overrides)
    return data


class RegistrationTests(TestCase):
    def test_save_all_data_creates_rows_in_all_four_tables(self):
        response = self.client.post(reverse("home"), registration_data())
        self.assertRedirects(response, reverse("home"))
        self.assertEqual(Membership.objects.count(), 1)
        self.assertEqual(Trainer.objects.count(), 1)
        member = Member.objects.get()
        self.assertEqual(member.membership.plan_name, "Gold")
        self.assertEqual(member.trainer.trainer_name, "Ali Raza")
        self.assertEqual(Payment.objects.get().member, member)

    def test_invalid_age_is_rejected_and_nothing_is_saved(self):
        response = self.client.post(reverse("home"), registration_data(age=0))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Membership.objects.count(), 0)
        self.assertEqual(Member.objects.count(), 0)

    def test_bad_phone_is_rejected(self):
        form = GymRegistrationForm(registration_data(member_phone="abc-123"))
        self.assertFalse(form.is_valid())
        self.assertIn("member_phone", form.errors)

    def test_zero_price_and_amount_are_rejected(self):
        form = GymRegistrationForm(registration_data(price="0", amount="0"))
        self.assertFalse(form.is_valid())
        self.assertIn("price", form.errors)
        self.assertIn("amount", form.errors)


class ModelValidationTests(TestCase):
    def test_membership_price_must_be_positive(self):
        membership = Membership(plan_name="Basic", duration=1, price=Decimal("0"))
        with self.assertRaises(ValidationError):
            membership.full_clean()

    def test_member_age_must_be_positive(self):
        membership = Membership.objects.create(plan_name="Basic", duration=1, price=Decimal("1000"))
        trainer = Trainer.objects.create(trainer_name="T", phone="03000000000", specialization="Yoga")
        member = Member(
            member_name="A", father_name="B", gender="Male", age=0, phone="03000000001",
            address="X", membership=membership, trainer=trainer,
        )
        with self.assertRaises(ValidationError):
            member.full_clean()


class ProtectTests(TestCase):
    def setUp(self):
        self.membership = Membership.objects.create(plan_name="Basic", duration=1, price=Decimal("1000"))
        self.trainer = Trainer.objects.create(trainer_name="T", phone="03000000000", specialization="Yoga")
        self.member = Member.objects.create(
            member_name="A", father_name="B", gender="Male", age=20, phone="03000000001",
            address="X", membership=self.membership, trainer=self.trainer,
        )

    def test_membership_in_use_cannot_be_deleted(self):
        response = self.client.post(reverse("membership_delete", args=[self.membership.pk]), follow=True)
        self.assertTrue(Membership.objects.filter(pk=self.membership.pk).exists())
        self.assertContains(response, "related records are linked to it")

    def test_member_with_payment_cannot_be_deleted(self):
        Payment.objects.create(member=self.member, payment_date=date(2026, 1, 1), amount=Decimal("100"), payment_method="Cash")
        self.client.post(reverse("member_delete", args=[self.member.pk]))
        self.assertTrue(Member.objects.filter(pk=self.member.pk).exists())


class ReceiptTests(TestCase):
    def setUp(self):
        membership = Membership.objects.create(plan_name="Gold", duration=6, price=Decimal("7500"))
        trainer = Trainer.objects.create(trainer_name="Ali Raza", phone="03001234567", specialization="Yoga")
        member = Member.objects.create(
            member_name="Ahmed Khan", father_name="Khan Sahib", gender="Male", age=25,
            phone="03219876543", address="Lahore", membership=membership, trainer=trainer,
        )
        self.payment = Payment.objects.create(
            member=member, payment_date=date(2026, 12, 1), amount=Decimal("7500"), payment_method="Cash",
        )

    def test_receipt_page_shows_details_and_print_button(self):
        response = self.client.get(reverse("payment_receipt", args=[self.payment.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ahmed Khan")
        self.assertContains(response, "Gold")
        self.assertContains(response, "window.print()")

    def test_receipt_pdf_is_downloadable(self):
        response = self.client.get(reverse("payment_receipt_pdf", args=[self.payment.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertIn(f"receipt_{self.payment.pk}.pdf", response["Content-Disposition"])
        self.assertTrue(b"".join(response.streaming_content).startswith(b"%PDF"))

    def test_missing_receipt_returns_404(self):
        response = self.client.get(reverse("payment_receipt", args=[99999]))
        self.assertEqual(response.status_code, 404)


class PagesTests(TestCase):
    def test_all_pages_load(self):
        for name in [
            "home", "membership_list", "trainer_list", "member_list", "payment_list",
            "join_report", "normalization",
        ]:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_join_report_aggregates(self):
        membership = Membership.objects.create(plan_name="Basic", duration=1, price=Decimal("1000"))
        trainer = Trainer.objects.create(trainer_name="T", phone="03000000000", specialization="Yoga")
        member = Member.objects.create(
            member_name="A", father_name="B", gender="Male", age=20, phone="03000000001",
            address="X", membership=membership, trainer=trainer,
        )
        with transaction.atomic():
            Payment.objects.create(member=member, payment_date=date(2026, 1, 1), amount=Decimal("100"), payment_method="Cash")
            Payment.objects.create(member=member, payment_date=date(2026, 2, 1), amount=Decimal("300"), payment_method="Card")
        response = self.client.get(reverse("join_report"))
        self.assertEqual(response.context["stats"]["total_payments"], Decimal("400"))
        self.assertEqual(response.context["stats"]["unique_paying_members"], 1)
        self.assertEqual(response.context["stats"]["total_members"], 1)
