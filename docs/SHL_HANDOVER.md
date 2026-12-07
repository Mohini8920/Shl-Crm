# SHL handover

## Implemented source foundation

- SHL-branded CRM entry and app metadata
- Separate SHL role names and role profiles
- Initial CRM and employee permission hooks
- CRM dashboard reuse and an initial HR dashboard metrics API
- Setup, backup, architecture, and role documentation

## Required before production use

- Install the apps on a disposable Frappe v16 bench and verify migrations.
- Complete a full DocType/API/report/export/attachment permission audit.
- Test CRM-only, HR-only, employee self-service, and super-admin accounts.
- Verify leave approval workflow, attendance privacy, and task assignment.
- Build and verify the frontend assets, dashboards, branding, and login page.
- Run integration tests and record the results before giving the base to interns
  as a working system.

The current source has not yet passed these integration checks. Treat it as a
development starting point, not a production-ready CRM + HRMS.

## Intern development sequence

1. Run the compatibility setup on a staging bench.
2. Create six test users and assign exactly one SHL role profile plus required compatibility roles.
3. Verify direct URL, API, export, attachment, report, and print access for cross-module denial.
4. Complete CRM role coverage in native CRM settings.
5. Configure HR leave policies and approvals.
6. Replace/verify the uploaded SHL logo asset in all file formats.
7. Configure real dashboard tiles and scheduled attendance updates.
8. Add automated playbook tests for login, CRUD, permissions, and responsive navigation.
