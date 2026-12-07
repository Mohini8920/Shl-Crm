# SHL role model

| Role | Intended access |
|---|---|
| SHL Super Admin | Full CRM and HR access; user and role administration |
| SHL CRM Manager | Full CRM records and CRM assignment |
| SHL CRM Executive | Permitted CRM records and follow-ups |
| SHL HR Manager | Full HR operations and leave decisions |
| SHL HR Executive | Permitted HR operations |
| SHL Employee | Own employee, attendance, leave, and assigned tasks |

The setup creates matching Role Profiles. Assign one role profile or explicit role set in the Frappe User form. Do not assign CRM and HR roles to the same employee account unless that cross-module access is intentionally required.

For SHL Super Admin, assign both `SHL Super Admin` and `System Manager`. For CRM users, retain or assign native Sales roles only as compatibility roles. HR and Employee records rely on ERPNext/HRMS permissions plus SHL backend query conditions.

User Permissions for Employee records are synchronized on Employee insert/update and with:

```bash
bench --site shl.localhost execute shl.permissions.sync_employee_permissions
```
