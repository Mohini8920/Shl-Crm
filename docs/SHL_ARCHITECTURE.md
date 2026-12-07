# SHL architecture

The unified site contains four Frappe apps:

- `frappe`: authentication, database, REST APIs, sessions, permissions
- `erpnext`: shared Employee and organization foundations
- `hrms`: HR, attendance, leave, recruitment, and performance
- `crm`: CRM records, dashboards, pipeline, activities, and tasks
- `shl`: role profiles, cross-module guards, branding defaults, and Employee Permission synchronization

CRM and HRMS retain separate upstream DocTypes and workflows. SHL does not duplicate Employee, Leave Application, Attendance, Lead, Deal, or Task DocTypes.

Security is enforced at Frappe permission hooks and document permissions. Frontend route and navigation checks are only usability controls.
