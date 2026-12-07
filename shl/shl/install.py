import frappe
from frappe.permissions import add_permission, update_permission_property


SHL_ROLES = [
	"SHL Super Admin",
	"SHL CRM Manager",
	"SHL CRM Executive",
	"SHL HR Manager",
	"SHL HR Executive",
	"SHL Employee",
]

CRM_DOCTYPES = [
	"CRM Lead",
	"CRM Deal",
	"CRM Organization",
	"CRM Task",
	"Contact",
]

HR_DOCTYPES = [
	"Employee",
	"Department",
	"Designation",
	"Attendance",
	"Leave Application",
	"Job Opening",
	"Job Applicant",
	"Task",
	"Appraisal",
]


def after_install():
	create_roles()
	create_role_profiles()
	add_permissions()
	set_shl_branding()
	frappe.db.commit()


def after_migrate():
	create_roles()
	create_role_profiles()
	add_permissions()
	set_shl_branding()


def create_roles():
	for role_name in SHL_ROLES:
		if frappe.db.exists("Role", role_name):
			continue
		frappe.get_doc(
			{
				"doctype": "Role",
				"role_name": role_name,
				"desk_access": 1,
				"disabled": 0,
			}
		).insert(ignore_permissions=True)


def create_role_profiles():
	profiles = {
		"SHL CRM Manager": ["SHL CRM Manager", "Sales Manager", "Sales User"],
		"SHL CRM Executive": ["SHL CRM Executive", "Sales User"],
		"SHL HR Manager": ["SHL HR Manager", "HR Manager", "Employee"],
		"SHL HR Executive": ["SHL HR Executive", "HR User"],
		"SHL Employee": ["SHL Employee", "Employee"],
		"SHL Super Admin": ["SHL Super Admin", "System Manager"],
	}

	for profile_name, roles in profiles.items():
		if frappe.db.exists("Role Profile", profile_name):
			continue
		doc = frappe.get_doc({"doctype": "Role Profile", "role_profile": profile_name})
		for role in roles:
			if frappe.db.exists("Role", role):
				doc.append("roles", {"role": role})
		doc.insert(ignore_permissions=True)


def add_permissions():
	for doctype in CRM_DOCTYPES:
		add_role_permissions(doctype, "SHL CRM Manager", read=True, write=True, create=True, delete=True)
		add_role_permissions(doctype, "SHL CRM Executive", read=True, write=True, create=True)
		add_role_permissions(doctype, "SHL Super Admin", read=True, write=True, create=True, delete=True)

	for doctype in HR_DOCTYPES:
		add_role_permissions(doctype, "SHL HR Manager", read=True, write=True, create=True, delete=True)
		add_role_permissions(doctype, "SHL HR Executive", read=True, write=True, create=True)
		add_role_permissions(doctype, "SHL Super Admin", read=True, write=True, create=True, delete=True)
		if doctype in {"Employee", "Attendance", "Leave Application", "Task"}:
			add_role_permissions(doctype, "SHL Employee", read=True)


def add_role_permissions(doctype, role, read=False, write=False, create=False, delete=False):
	if not frappe.db.exists("DocType", doctype):
		return
	if not frappe.db.exists("Custom DocPerm", {"parent": doctype, "role": role, "permlevel": 0}):
		add_permission(doctype, role, 0)
	for ptype, value in (
		("read", read),
		("write", write),
		("create", create),
		("delete", delete),
	):
		update_permission_property(doctype, role, 0, ptype, int(value))


def set_shl_branding():
	if not frappe.db.exists("DocType", "FCRM Settings"):
		return
	settings = frappe.get_single("FCRM Settings")
	settings.brand_name = "SHL Management System"
	settings.brand_logo = "/assets/crm/images/shl-logo.png"
	settings.favicon = "/assets/crm/images/shl-logo.png"
	settings.save(ignore_permissions=True)

	set_website_branding()


def set_website_branding():
	for doctype in ("System Settings", "Website Settings"):
		if not frappe.db.exists("DocType", doctype):
			continue
		doc = frappe.get_single(doctype)
		meta = frappe.get_meta(doctype)
		values = {}
		if meta.get_field("app_name"):
			values["app_name"] = "SHL Management System"
		if meta.get_field("brand_name"):
			values["brand_name"] = "Social House Learning"
		if meta.get_field("favicon"):
			values["favicon"] = "/assets/crm/images/shl-logo.png"
		if meta.get_field("brand_html"):
			values["brand_html"] = "<span>SHL Management System</span>"
		for fieldname, value in values.items():
			setattr(doc, fieldname, value)
		doc.save(ignore_permissions=True)
