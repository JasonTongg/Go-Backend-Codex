After login, the client (a browser or a mobile app) has to store the token somewhere. Where it is stored decides **which attacks can steal it**.

Two attacks to know first:

- **XSS** (*Cross-Site Scripting*): an attacker manages to run malicious JavaScript on our web page, for example through a comment that was not escaped. That script can read anything JavaScript can read.
- **CSRF** (*Cross-Site Request Forgery*): the user is logged in to our site, then opens another site. That other site quietly sends a request to our site, and the browser automatically attaches the user's cookies.

| Where | XSS (malicious script on the page) | CSRF (another site sends a request) | Notes |
| --- | --- | --- | --- |
| `localStorage` / `sessionStorage` | **can be stolen** | safe | easiest, riskiest |
| A variable in JavaScript memory | harder to steal | safe | lost when the page reloads |
| Cookie with `HttpOnly; Secure; SameSite` | JavaScript cannot read it | needs `SameSite` or a CSRF token | recommended for web apps |
| Mobile: Keychain (iOS) / Keystore (Android) | – | – | avoid plain, unencrypted storage |

## Recommended pattern for web apps

For web apps, this combination is the most common because it takes the best of each place:

- The **access token** lives in JavaScript memory (a plain variable) and is sent in the `Authorization` header.
- The **refresh token** lives in an `HttpOnly` cookie that is only sent to the refresh endpoint.

What happens when the page reloads? The access token in memory is gone, so the app calls `/auth/refresh` right away. The browser sends the refresh token cookie automatically and the server returns a new access token. The user does not have to log in again.

```anim
{
  "title": "Page reload: a new access token from the refresh-token cookie",
  "layout": "sequence",
  "nodes": [
    {"id": "br", "label": "browser"},
    {"id": "api", "label": "API"}
  ],
  "edges": [
    {"id": "open", "from": "br", "to": "br", "label": "open page: no access token"},
    {"id": "ref", "from": "br", "to": "api", "label": "`POST /auth/refresh`"},
    {"id": "new", "from": "api", "to": "br", "label": "new access token", "dashed": true}
  ],
  "steps": [
    {"nodes": ["br"], "edges": ["open"], "text": "The page reloads, so the access token in JavaScript memory is gone."},
    {"nodes": ["api"], "edges": ["ref"], "token": {"edge": "ref", "label": "cookie"}, "text": "The app calls `/auth/refresh` right away; the browser sends the refresh-token cookie automatically."},
    {"nodes": ["br"], "edges": ["new"], "token": {"edge": "new", "label": "access token"}, "text": "The server returns a new access token, so the user doesn't have to log in again."}
  ]
}
```

Server code to set and clear the refresh token cookie:

```go
// setRefreshCookie stores the refresh token in a cookie. maxAge -1 = delete the cookie.
func setRefreshCookie(c *fiber.Ctx, token string, maxAge int) {
	c.Cookie(&fiber.Cookie{
		Name:     "refresh_token",
		Value:    token,
		Path:     "/auth",                        // only sent to /auth/...
		MaxAge:   maxAge,                         // in seconds
		HTTPOnly: true,                           // JavaScript can't read it
		Secure:   true,                           // HTTPS only
		SameSite: fiber.CookieSameSiteStrictMode, // not sent from other sites
	})
}

// at login and refresh: the cookie lives as long as the token in Redis
setRefreshCookie(c, refresh, int(refreshTTL.Seconds()))

// at logout
setRefreshCookie(c, "", -1)
```

In the refresh endpoint, read the cookie:

```go
oldToken := c.Cookies("refresh_token")
if oldToken == "" {
	return fiber.ErrUnauthorized
}
access, refresh, err := Refresh(c.UserContext(), rdb, secret, oldToken)
```

What each cookie attribute does:

| Cookie attribute | What it does |
| --- | --- |
| `HttpOnly` | JavaScript cannot read the cookie, so XSS cannot steal it |
| `Secure` | only sent over HTTPS |
| `SameSite=Strict` | not sent when the request comes from another site (protects against CSRF) |
| `Path=/auth` | not attached to every API request |
| `MaxAge` | the cookie's lifetime; `-1` deletes it |

**Gotcha:** if the frontend and the API are on different domains (for example `app.example.com` and `api.other.com`), `SameSite=Strict` can stop the cookie from being sent. In that case, use `SameSite=Lax` or `None` (which requires `Secure`), and add CSRF protection.

## General rules

- **Always use HTTPS.** Without it, tokens can be sniffed on the network, for example on public WiFi.
- **Never put tokens in URLs**, except short-lived one-time links such as password resets.
- **XSS is still dangerous** even when the token is safe in a cookie. A malicious script cannot read the cookie, but it can still send requests as the user while the page is open. Prevent XSS by escaping output and using a Content Security Policy.
