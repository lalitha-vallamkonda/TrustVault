
# AI Assistance and Development Log

## AI Tools Used
ChatGPT was used as an AI coding assistant during development.

## Areas Where AI Assistance Was Used
- Django project setup and configuration
- User authentication
- Document upload and validation
- Document viewing and downloading
- Document sharing and access revocation
- Audit logging and hash-chain verification
- Debugging and testing

## Errors and Corrections
- PowerShell initially blocked virtual environment activation. This was resolved using a process-scoped execution policy.
- The login URL initially returned 404 because the login route and template were missing. The route and template were added.
- The local website was unavailable whenever the Django development server was stopped. Restarting the server resolved this.
- Document access was implemented with server-side permission checks.

## Developer Verification
The developer manually tested login, document upload, viewing, downloading, sharing with a second user, and removal of shared access.

## Remaining Improvements
Automated security tests, stronger file validation, production deployment and external protection of the audit hash chain remain to be completed.
