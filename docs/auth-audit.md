# Auth audit: breaking my own auth (BE106 Unit 2, Lesson 10)

Evidence that the authentication layer behaves as intended, captured by
attacking it directly rather than assuming it works.

## 1. Passwords are stored only as one-way hashes

Throwaway user: test+hash1@example.com (disposable test password
CorrectHorseBattery7, not a real credential).

Stored password_hash (inspected via `flask shell`):

    scrypt:32768:8:1$INoR8r38q2CaGBfp$c8e1a9591482b623...[redacted]...12a8bbeccf83590b3

- Werkzeug scrypt: cost params N=32768, r=8, p=1, a per-user random salt, then
  the derived key. Total length 162 chars.
- password_hash.startswith("scrypt:") -> True
- password_hash == "CorrectHorseBattery7" -> False

The plaintext is never stored, and scrypt is one-way, so the stored value cannot
be reversed back to the password. Verification only re-hashes a candidate and
compares.

## 2. Wrong-password attack is rejected (401)

Command:

    curl -i -X POST http://localhost:5001/auth/login \
      -H "Content-Type: application/json" \
      -d '{"email":"test+hash1@example.com","password":"CorrectHorseBattery8"}'

Response:

    HTTP/1.1 401 UNAUTHORIZED
    Content-Type: application/json
    Content-Length: 63

    {"code":"UNAUTHORIZED","message":"Invalid email or password."}

The same request with the correct password returns 200 with an access token. The
error is deliberately generic so it does not reveal whether the email or the
password was wrong (no user enumeration).

## 3. Authorization matrix on protected routes

Measured live against a running dev server on port 5001:

| Route            | No token | Bad token | Valid non-admin | Valid admin |
|------------------|----------|-----------|-----------------|-------------|
| GET /auth/me     | 401      | 401       | 200 (own data)  | 200         |
| PATCH /auth/me   | 401      | 401       | 200 (own data)  | 200         |
| GET /admin/users | 401      | 401       | 403             | 200         |

- 401 body: {"code":"UNAUTHORIZED","message":"Authentication required."}
  (TOKEN_EXPIRED when the token is expired)
- 403 body: {"code":"FORBIDDEN","message":"Admin privileges required."}

401 = authentication failure (identity not established); 403 = authorization
failure (identity known but lacking permission).
