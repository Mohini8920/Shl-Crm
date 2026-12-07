app_name = "shl"
app_title = "SHL Management System"
app_publisher = "Social House Learning"
app_description = "Unified CRM and HRM foundation"
app_email = "admin@socialhouselearning.com"
app_license = "MIT"
app_logo_url = "/assets/crm/images/shl-logo.png"
required_apps = ["frappe/erpnext", "frappe/hrms", "frappe/crm"]

add_to_apps_screen = [
	{
		"name": "crm",
		"logo": "/assets/crm/images/shl-logo.png",
		"title": "SHL CRM",
		"route": "/crm",
		"has_permission": "crm.api.check_app_permission",
	},
	{
		"name": "hrms",
		"logo": "/assets/crm/images/shl-logo.png",
		"title": "SHL HRM",
		"route": "/app/hr",
		"has_permission": "hrms.hr.utils.check_app_permission",
	},
]

after_install = "shl.install.after_install"
after_migrate = "shl.install.after_migrate"

permission_query_conditions = {
	"CRM Lead": "shl.permissions.crm_permission_query",
	"CRM Deal": "shl.permissions.crm_permission_query",
	"CRM Organization": "shl.permissions.crm_permission_query",
	"CRM Task": "shl.permissions.crm_permission_query",
	"Contact": "shl.permissions.crm_permission_query",
	"Employee": "shl.permissions.employee_permission_query",
	"Attendance": "shl.permissions.attendance_permission_query",
	"Leave Application": "shl.permissions.leave_permission_query",
	"Task": "shl.permissions.task_permission_query",
}

has_permission = {
	"Employee": "shl.permissions.employee_has_permission",
	"Attendance": "shl.permissions.employee_has_permission",
	"Leave Application": "shl.permissions.employee_has_permission",
	"Task": "shl.permissions.task_has_permission",
}

doc_events = {
	"Employee": {
		"after_insert": "shl.permissions.sync_employee_user_permissions",
		"on_update": "shl.permissions.sync_employee_user_permissions",
	},
}
