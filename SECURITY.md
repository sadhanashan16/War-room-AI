# Security Policy

## Reporting a vulnerability
Please open a private security advisory on GitHub instead of a public issue.

## Controls in place
| Area | Control |
| --- | --- |
| Passwords | bcrypt with per-password salt; 8+ chars containing letters and digits; constant-time check for unknown users |
| Tokens | HS256 JWT with `exp`, `iat`, `iss`, `jti` and `type` claims; issuer and type enforced on decode |
| Brute force | Login locks out after 5 failures in 5 minutes per IP + username (HTTP 429) |
| Secrets | `JWT_SECRET_KEY` must be 32+ chars and non-default when `ENVIRONMENT=production`, otherwise the app refuses to start; `.env` is git-ignored |
| Transport / browser | CSP, `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy`, HSTS in production; CORS limited to configured origins, methods and headers |
| Uploads | Magic-byte sniffing, MIME allow-list, size limit, random server-side file names, path-traversal guard |
| Model files | The pickled classifier is only loaded when its SHA-256 matches the checksum written at training time |
| Errors | Centralized handlers return generic JSON errors without stack traces |
| Supply chain | `pip-audit` and `npm audit` run in CI |
| Container | Dockerfile runs as a non-root user |

## Production checklist
1. Set `ENVIRONMENT=production` and a random `JWT_SECRET_KEY` (`python -c "import secrets; print(secrets.token_urlsafe(48))"`).
2. Serve behind HTTPS and set `CORS_ORIGINS` to your real frontend origin.
3. Use PostgreSQL via `DATABASE_URL`.
4. For multiple workers replace the in-memory login limiter (`app/core/rate_limit.py`) with a shared store such as Redis.
