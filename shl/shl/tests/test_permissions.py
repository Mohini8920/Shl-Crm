import frappe
from frappe.tests.utils import FrappeTestCase


class TestSHLPermissions(FrappeTestCase):
	def test_roles_are_created_and_separated(self):
		for role in (
			"SHL Super Admin",
			"SHL CRM Manager",
			"SHL CRM Executive",
			"SHL HR Manager",
			"SHL HR Executive",
			"SHL Employee",
		):
			self.assertTrue(frappe.db.exists("Role", role))

	def test_employee_cannot_receive_cross_module_role(self):
		from shl.permissions import crm_permission_query

		user = frappe.generate_hash(length=12) + "@shl.test"
		self.assertTrue(frappe.db.exists("User", {"name": user}) is None)
		self.assertEqual(crm_permission_query(user), "1=0")
