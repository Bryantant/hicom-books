# Copyright (c) 2026, Frappe Technologies Pvt. Ltd. and Contributors
# See license.txt

import frappe
from frappe.model.naming import InvalidNamingSeriesError, make_autoname
from frappe.tests import IntegrationTestCase

from frappe_books.tests.accounting import (
	enable_features,
	make_account,
	make_invoice,
	make_item,
	make_number_series,
	make_party,
	unique_name,
)


class IntegrationTestBooksNumberSeries(IntegrationTestCase):
	def test_names_count_in_frappe_series_from_the_start(self):
		prefix = f"TEST-{frappe.generate_hash(length=6)}-"
		series = make_series(prefix, start=7, pad_zeros=3)

		self.assertEqual(make_autoname(series.pattern), f"{prefix}007")
		self.assertEqual(make_autoname(series.pattern), f"{prefix}008")
		self.assertEqual(frappe.db.get_value("Series", prefix, "current", order_by="name"), 8)
		self.assertEqual(series.current, 8)

	def test_documents_are_named_from_their_series(self):
		series = frappe.get_doc("Books Number Series", make_number_series("JournalEntry"))
		journal = frappe.get_doc({"doctype": "Books Journal Entry", "number_series": series.name})
		journal.set_new_name()

		self.assertEqual(journal.name, f"{series.name}001")
		self.assertEqual(series.current, 1)

	def test_interface_reads_the_counter_from_frappe_series(self):
		series = make_series(f"TEST-{frappe.generate_hash(length=6)}-", start=1001)

		self.assertEqual(frappe.get_doc("Books Number Series", series.name).as_dict().current, 1000)
		self.assertIn(series.name, frappe.get_list("Books Number Series", pluck="name"))

	def test_saving_the_series_does_not_change_its_counter(self):
		series = frappe.get_doc("Books Number Series", make_number_series("SalesInvoice"))
		series.update({"current": 500})
		series.save()

		self.assertEqual(series.current, 0)

	def test_recreated_series_continues_after_the_names_it_gave(self):
		prefix = f"TEST-{frappe.generate_hash(length=6)}-"
		make_autoname(make_series(prefix, start=1001).pattern)
		frappe.delete_doc("Books Number Series", prefix)

		self.assertEqual(make_series(prefix, start=1).current, 1001)

	def test_renamed_series_counts_from_the_start(self):
		series = make_series(f"TEST-{frappe.generate_hash(length=6)}-", start=1001)
		new_prefix = f"TEST-{frappe.generate_hash(length=6)}-"
		series.rename(new_prefix)

		self.assertEqual(make_autoname(series.pattern), f"{new_prefix}1001")

	def test_rejects_unsafe_prefix(self):
		self.assertRaisesRegex(
			frappe.ValidationError,
			"cannot be used /, \\?, &, =, % in a Number Series name",
			make_series,
			"BAD/",
		)

	def test_rejects_prefix_frappe_cannot_name_with(self):
		self.assertRaises(InvalidNamingSeriesError, make_series, "BAD@")

	def test_needs_a_reference_type_a_document_can_use(self):
		series = frappe.get_doc(
			{"doctype": "Books Number Series", "name": f"TEST-{frappe.generate_hash(length=6)}-"}
		)
		self.assertRaises(frappe.MandatoryError, series.insert)
		series.reference_type = "-"
		self.assertRaises(frappe.ValidationError, series.insert)

	def test_documents_take_only_a_series_of_their_type(self):
		journal = frappe.get_doc(
			{"doctype": "Books Journal Entry", "number_series": make_number_series("Payment")}
		)
		self.assertRaisesRegex(frappe.ValidationError, "is not for Books Journal Entry", journal.insert)


class IntegrationTestTypedNumbers(IntegrationTestCase):
	"""A series with typed numbers names each sales invoice from the number on the pre-printed book."""

	def setUp(self):
		enable_features()
		receivable = make_account("Typed Receivable", account_type="Receivable")
		income = make_account("Typed Sales", root_type="Income", account_type="Income Account")
		expense = make_account("Typed Expense", root_type="Expense", account_type="Expense Account")
		self.item = make_item(income.name, expense.name).name
		self.party = make_party(receivable.name).name
		self.receivable, self.income = receivable.name, income.name
		self.series = make_series(f"TEST-{frappe.generate_hash(length=6)}-", typed_numbers=1)

	def invoice(self, **values):
		values.setdefault("number_series", self.series.name)
		return make_invoice("Books Sales Invoice", self.party, self.receivable, self.item, self.income, **values)

	def test_invoice_takes_the_typed_number_as_its_name(self):
		number = unique_name("05309")
		invoice = self.invoice(typed_number=f"  {number} ")

		self.assertEqual(invoice.name, number)
		self.assertEqual(invoice.typed_number, number)
		self.assertEqual(invoice.typed_series, 1)

	def test_series_counter_is_not_used(self):
		self.invoice(typed_number=unique_name("A"))

		self.assertEqual(self.series.current, 0)

	def test_number_is_required(self):
		self.assertRaisesRegex(frappe.MandatoryError, "Type the Invoice No", self.invoice)

	def test_number_cannot_be_used_twice(self):
		number = unique_name("05310")
		self.invoice(typed_number=number)

		self.assertRaisesRegex(
			frappe.ValidationError, "05310.* is already used", self.invoice, typed_number=number
		)

	def test_number_cannot_hold_url_characters(self):
		self.assertRaisesRegex(frappe.ValidationError, "cannot be used", self.invoice, typed_number="05/311")

	def test_preview_tells_the_form_to_ask_for_the_number(self):
		invoice = frappe.get_doc({"doctype": "Books Sales Invoice", "number_series": self.series.name})
		invoice.set_number_series()
		self.assertEqual(invoice.typed_series, 1)

		invoice.number_series = make_number_series("SalesInvoice")
		invoice.set_number_series()
		self.assertEqual(invoice.typed_series, 0)

	def test_copy_leaves_the_number_to_type_again(self):
		invoice = self.invoice(typed_number=unique_name("05312"))

		self.assertFalse(frappe.copy_doc(invoice, ignore_no_copy=False).typed_number)

	def test_automatic_series_ignores_a_typed_number(self):
		series = make_number_series("SalesInvoice")
		invoice = self.invoice(number_series=series, typed_number="IGNORED")

		self.assertEqual(invoice.name, f"{series}001")

	def test_only_documents_with_a_number_field_take_typed_numbers(self):
		self.assertRaisesRegex(
			frappe.ValidationError,
			"cannot take typed numbers",
			make_series,
			f"TEST-{frappe.generate_hash(length=6)}-",
			reference_type="JournalEntry",
			typed_numbers=1,
		)


def make_series(prefix, start=1, pad_zeros=4, reference_type="SalesInvoice", typed_numbers=0):
	return frappe.get_doc(
		{
			"doctype": "Books Number Series",
			"name": prefix,
			"start": start,
			"pad_zeros": pad_zeros,
			"reference_type": reference_type,
			"typed_numbers": typed_numbers,
		}
	).insert()
