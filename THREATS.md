
# TrustVault - Security Threat Model

## 1. Assets to Protect
- User login credentials
- Uploaded documents
- Document permissions
- Audit logs
- User account information

## 2. Potential Threats

### Unauthorized Document Access
A user may try to access another user's private document by changing the document ID or URL.

Mitigation: Authentication and server-side permission checks are implemented before document viewing and downloading.

### Unauthorized Sharing
A user may try to share documents owned by another user.

Mitigation: Only the document owner can share or revoke document access.

### Access After Revocation
A recipient may try to access a document after their permission is revoked.

Mitigation: Permissions are checked on every document request.

### Malicious File Upload
An attacker may upload an unsupported or oversized file.

Mitigation: The application restricts allowed file extensions and limits uploads to 5 MB. Further content validation is required.

### Audit Log Tampering
An attacker may attempt to modify or delete audit records.

Mitigation: Audit records use SHA-256 hash chaining, and ordinary model-level updates and deletions are blocked.

## 3. Remaining Risks
- SQLite does not provide strong concurrent write locking for the audit chain.
- A privileged database attacker could rewrite the entire hash chain.
- File content and MIME types need stronger validation.
- Production deployment requires HTTPS, secure settings and private file storage.

## 4. Security Improvements
- Use PostgreSQL in production.
- Add stronger file validation.
- Protect audit records with external hash anchoring.
- Configure secure cookies and HTTPS.
- Perform regular security testing.
