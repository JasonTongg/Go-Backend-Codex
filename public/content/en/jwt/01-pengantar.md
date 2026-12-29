A **JWT** (*JSON Web Token*) is a token holding user data that the server has **signed**. The data inside is called **claims**, for example "this user's ID is `user-123` and their role is `admin`".

Think of a concert ticket with an official stamp. Anyone can read what is printed on the ticket. But only the organisers have the real stamp, so a fake ticket is caught right away. A JWT works the same way: anyone can read what is inside, but only the holder of the key can produce a valid signature. That is why a server can trust a token's contents **without storing it in a database**.

**Commonly used for:**

- API authentication (checking "who is calling this API")
- service-to-service login (microservices)
- mobile apps
- single sign-on (log in once, get into several apps)
- one-time links, such as password reset links

## What a JWT looks like

This section shows what is inside a JWT, so you know what is actually sent with every request.

A JWT has **three parts separated by dots**: `header.payload.signature`. Each part is encoded with **base64url**, a way of turning data into text that is safe to put in a URL or a header. It is not encryption, it only changes the format.

A full sample token:

```text
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ1c2VyLTEyMyIsInJvbGUiOiJhZG1pbiIsImlhdCI6MTc5NjExMjAwMCwiZXhwIjoxNzk2MTEyOTAwfQ.qwTM9p3zUjSr0I9yyCpMgs9K7z8QU0jlFLcnHYGjPKo
```

Decoded (this sample token is signed with the secret `contoh-secret-jangan-dipakai`):

```json
// header: algorithm and token type
{ "alg": "HS256", "typ": "JWT" }

// payload: the claims
{ "sub": "user-123", "role": "admin", "iat": 1796112000, "exp": 1796112900 }
```

The signature is calculated from the header and the payload, plus a secret only the server knows:

```text
signature = HMAC-SHA256( base64url(header) + "." + base64url(payload), secret )
```

| Part | Contents | Readable by others? |
| --- | --- | --- |
| Header | signing algorithm (`alg`), type (`typ`), sometimes a key ID (`kid`) | yes |
| Payload | claims: who the user is, when the token expires, and other data | **yes** |
| Signature | proof that the header and payload were made by the key holder and not changed | – |

> **The payload is only encoded, not encrypted.** Anyone can paste a token into jwt.io and read it. Never put passwords, card numbers, or secrets in a JWT.

So what is the signature for? It stops anyone from changing the token. If a single character in the payload changes (say `"role":"user"` becomes `"admin"`), the signature no longer matches and the server rejects the token.

**In short:** anyone can **read** a JWT, but nobody can **change** it without being caught.

## Login flow with JWT

This is how a JWT is used, from login to the requests that follow:

1. The client sends a username and password to `POST /auth/login`.
2. The server checks the password, then creates a short-lived JWT and signs it.
3. The client stores the token and sends it with every request, in a header: `Authorization: Bearer <token>`.
4. The server checks the signature and expiry **without a database query**, then uses the `sub` claim as the user ID.

```anim
{
  "title": "The login flow with JWT",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "server", "label": "server"}
  ],
  "edges": [
    {"id": "login", "from": "client", "to": "server", "label": "`POST /auth/login`"},
    {"id": "make", "from": "server", "to": "server", "label": "check password, make JWT"},
    {"id": "tok", "from": "server", "to": "client", "label": "JWT", "dashed": true},
    {"id": "store", "from": "client", "to": "client", "label": "store the token"},
    {"id": "req", "from": "client", "to": "server", "label": "`Authorization: Bearer <token>`"},
    {"id": "verify", "from": "server", "to": "server", "label": "check signature + `exp`"}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["login"], "token": {"edge": "login", "label": "login"}, "text": "The client sends the username and password to `POST /auth/login`."},
    {"nodes": ["server"], "edges": ["make"], "text": "The server checks the password, then makes a short-lived JWT and signs it."},
    {"nodes": ["client"], "edges": ["tok"], "token": {"edge": "tok", "label": "JWT"}, "text": "The server sends the token to the client."},
    {"nodes": ["client"], "edges": ["store"], "text": "The client stores the token."},
    {"nodes": ["server"], "edges": ["req"], "token": {"edge": "req", "label": "JWT"}, "text": "On every request, the client sends the token in the `Authorization: Bearer <token>` header."},
    {"nodes": ["server"], "edges": ["verify"], "text": "The server checks the signature and expiry **without a database query**, then uses the `sub` claim as the user ID."}
  ]
}
```

## JWT vs session token

Before JWT, the usual way to handle login was a **session token**: the server hands out a random string and stores "this string belongs to which user" in a database or Redis. This table compares the two.

| | Session token | JWT |
| --- | --- | --- |
| Token contents | a meaningless random string | user data plus a signature |
| Check on each request | lookup in a database or Redis | signature check in memory |
| Logout and revoking access | delete the session, takes effect at once | hard: the token stays valid until `exp` |
| Size in the header | about 32–64 bytes | about 200–1,000 bytes |
| Good fit for | a single web app | APIs, many services, mobile |

JWT's main weakness: **a token cannot be taken back** once issued. Like a ticket that has already been handed out, it stays valid until its date runs out.

That is why a sound JWT design almost always uses two things:

- a short-lived access token plus a refresh token (chapter 5, Access Tokens & Refresh Tokens)
- when needed, a denylist, which is a list of rejected tokens (chapter 6, Logout & Revoking Tokens)

## Standard claims

Some claim names are agreed on by everyone, so every library understands what they mean. These claims are defined in RFC 7519 (the official JWT standard document). Use these names instead of inventing your own.

| Claim | Name | Contents |
| --- | --- | --- |
| `iss` | Issuer | who created the token, e.g. `"auth.example.com"` |
| `sub` | Subject | who the token belongs to, usually the user ID |
| `aud` | Audience | who the token is for, e.g. `"api.example.com"` |
| `exp` | Expiration Time | when the token expires |
| `nbf` | Not Before | the token is not valid before this time |
| `iat` | Issued At | when the token was created |
| `jti` | JWT ID | a unique token ID, used to revoke the token |

A sample payload that uses every claim in the table:

```json
{
  "iss": "auth.example.com", // the server that created the token
  "sub": "user-123",         // ID of the user who owns the token
  "aud": "api.example.com",  // the API allowed to accept the token
  "exp": 1796112900,         // expires 15 minutes after iat
  "nbf": 1796112000,         // valid from the moment it is created
  "iat": 1796112000,         // when the token was created (Unix seconds)
  "jti": "9f1c2e7a-4b3d-4c8e-a1f0-2d6b5e8c7a91" // unique token ID
}
```

**Gotcha:** times in a JWT are always **Unix seconds** (the number of seconds since 1 January 1970), not milliseconds. If `exp` holds milliseconds, the token will not expire for thousands of years.
