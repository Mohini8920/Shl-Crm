import frappe
from frappe import _


@frappe.whitelist()
def get_access():
	roles = set(frappe.get_roles())
	super_admin = bool({"Administrator", "System Manager", "SHL Super Admin"} & roles)
	crm = super_admin or bool(
		{"SHL CRM Manager", "SHL CRM Executive", "Sales Manager", "Sales User"} & roles
	)
	hr = super_admin or bool(
		{"SHL HR Manager", "SHL HR Executive", "HR Manager", "HR User", "SHL Employee", "Employee"}
		& roles
	)
	employee = bool({"SHL Employee", "Employee"} & roles) and not hr
	return {
		"roles": sorted(roles),
		"can_access_crm": crm,
		"can_access_hr": hr,
		"is_employee": employee,
		"can_manage_users": super_admin,
	}


@frappe.whitelist()
def get_hr_dashboard():
	roles = set(frappe.get_roles())
	if not (
		{"Administrator", "System Manager", "SHL Super Admin", "SHL HR Manager", "SHL HR Executive", "HR Manager", "HR User"}
		& roles
	):
		frappe.throw(_("You do not have permission to access HR dashboards"), frappe.PermissionError)

	today = frappe.utils.today()
	return {
		"total_employees": frappe.db.count("Employee"),
		"active_employees": frappe.db.count("Employee", {"status": "Active"}),
		"present_today": frappe.db.count("Attendance", {"attendance_date": today, "status": "Present"}),
		"absent_today": frappe.db.count("Attendance", {"attendance_date": today, "status": "Absent"}),
		"pending_leave_requests": frappe.db.count("Leave Application", {"status": "Open"}),
		"departments": frappe.get_all(
			"Department",
			fields=["department_name", "is_group"],
			limit=100,
		),
	}
