import frappe
from frappe import _


SUPER_ROLES = {"System Manager", "SHL Super Admin"}
CRM_ROLES = {"SHL CRM Manager", "SHL CRM Executive", "Sales Manager", "Sales User"}
CRM_MANAGER_ROLES = {"SHL CRM Manager", "Sales Manager"}
HR_ROLES = {"SHL HR Manager", "SHL HR Executive", "HR Manager", "HR User"}
EMPLOYEE_ROLES = {"SHL Employee", "Employee"}


def has_role(user, roles):
	return bool(roles & set(frappe.get_roles(user)))


def crm_permission_query(user=None):
	user = user or frappe.session.user
	if user == "Administrator" or has_role(user, SUPER_ROLES | CRM_ROLES):
		return ""
	return "1=0"


def employee_permission_query(user=None):
	user = user or frappe.session.user
	if user == "Administrator" or has_role(user, SUPER_ROLES | HR_ROLES):
		return ""
	if not has_role(user, EMPLOYEE_ROLES):
		return "1=0"
	employee = get_employee_for_user(user)
	if not employee:
		return "1=0"
	return f"`tabEmployee`.`name` = {frappe.db.escape(employee)}"


def attendance_permission_query(user=None):
	user = user or frappe.session.user
	if user == "Administrator" or has_role(user, SUPER_ROLES | HR_ROLES):
		return ""
	if not has_role(user, EMPLOYEE_ROLES):
		return "1=0"
	employee = get_employee_for_user(user)
	if not employee:
		return "1=0"
	return f"`tabAttendance`.`employee` = {frappe.db.escape(employee)}"


def leave_permission_query(user=None):
	user = user or frappe.session.user
	if user == "Administrator" or has_role(user, SUPER_ROLES | HR_ROLES):
		return ""
	if not has_role(user, EMPLOYEE_ROLES):
		return "1=0"
	employee = get_employee_for_user(user)
	if not employee:
		return "1=0"
	return f"`tabLeave Application`.`employee` = {frappe.db.escape(employee)}"


def employee_has_permission(doc, ptype, user):
	user = user or frappe.session.user
	if user == "Administrator" or has_role(user, SUPER_ROLES | HR_ROLES):
		return True
	if not has_role(user, EMPLOYEE_ROLES):
		return False
	employee = get_employee_for_user(user)
	if not employee:
		return False
	if doc.doctype == "Employee":
		return doc.name == employee
	return doc.employee == employee


def task_permission_query(user=None):
	user = user or frappe.session.user
	if user == "Administrator" or has_role(user, SUPER_ROLES | HR_ROLES):
		return ""
	if not has_role(user, EMPLOYEE_ROLES):
		return "1=0"
	employee = get_employee_for_user(user)
	if not employee:
		return "1=0"
	return (
		f"`tabTask`.`owner` = {frappe.db.escape(user)} OR "
		"EXISTS (SELECT 1 FROM `tabToDo` "
		"WHERE `tabToDo`.`reference_type` = 'Task' "
		"AND `tabToDo`.`reference_name` = `tabTask`.`name` "
		f"AND `tabToDo`.`allocated_to` = {frappe.db.escape(user)} "
		"AND `tabToDo`.`status` != 'Cancelled')"
	)


def task_has_permission(doc, ptype, user):
	user = user or frappe.session.user
	if user == "Administrator" or has_role(user, SUPER_ROLES | HR_ROLES):
		return True
	if not has_role(user, EMPLOYEE_ROLES):
		return False
	if getattr(doc, "owner", None) == user:
		return True
	return frappe.db.exists("ToDo", {"reference_type": "Task", "reference_name": doc.name, "allocated_to": user})


def get_employee_for_user(user):
	return frappe.db.get_value("Employee", {"user_id": user, "status": "Active"}, "name")


def build_employee_filter(employee):
	return f"`tabEmployee`.name = {frappe.db.escape(employee)}"


def sync_employee_user_permissions(doc=None, method=None):
	if not doc or doc.doctype != "Employee" or not getattr(doc, "user_id", None):
		return
	if not frappe.db.exists("DocType", "User Permission"):
		return
	user = doc.user_id
	if frappe.db.exists("User Permission", {"user": user, "allow": "Employee", "for_value": doc.name}):
		return
	frappe.get_doc(
		{
			"doctype": "User Permission",
			"user": user,
			"allow": "Employee",
			"for_value": doc.name,
			"apply_to_all_doctypes": 0,
		}
	).insert(ignore_permissions=True)


@frappe.whitelist()
def sync_employee_permissions():
	frappe.only_for(("System Manager", "SHL Super Admin"), True)
	count = 0
	for employee in frappe.get_all("Employee", filters={"status": "Active", "user_id": ["is", "set"]}, fields=["name", "user_id"]):
		class EmployeeDoc:
			doctype = "Employee"
			name = employee.name
			user_id = employee.user_id

		sync_employee_user_permissions(EmployeeDoc())
		count += 1
	return {"synced": count}
