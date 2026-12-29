So far we have used HS256 with a single secret. This chapter explains the other algorithm choices, and when you need them.

The algorithm decides two things: how a token is signed, and **who has to hold the key**.

There are two main kinds:

- **Symmetric** (HS256): one and the same key is used to sign and to check. Like a single padlock key that both locks and unlocks.
- **Asymmetric** (RS256, ES256, EdDSA): there is a pair of keys. The **private key** signs and must be kept secret. The **public key** can only check, and may be shared with anyone. Like a handwritten signature on an ID card: anyone can compare your signature, but only you can produce it.

| Algorithm | Type | Key that signs | Key that verifies | Good fit for |
| --- | --- | --- | --- | --- |
| `HS256` | HMAC (symmetric) | a secret | the **same** secret | one service that both creates and verifies tokens |
| `RS256` | RSA (asymmetric) | private key (≥ 2048 bits) | public key | many services, or third parties that verify too |
| `ES256` | ECDSA P-256 (asymmetric) | private key | public key | same as RS256, with a smaller signature |
| `EdDSA` | Ed25519 (asymmetric) | private key | public key | same, fast and compact |

The signing and verifying keys for each row of the table:

```go
// HS256: the same secret signs and verifies
secret := []byte(os.Getenv("JWT_SECRET"))
signed, err := jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString(secret)

// RS256: sign with a 2048-bit RSA private key
rsaKey, err := rsa.GenerateKey(rand.Reader, 2048)
signed, err = jwt.NewWithClaims(jwt.SigningMethodRS256, claims).SignedString(rsaKey)
rsaPub := &rsaKey.PublicKey // used for verification

// ES256: sign with an ECDSA private key on the P-256 curve
ecKey, err := ecdsa.GenerateKey(elliptic.P256(), rand.Reader)
signed, err = jwt.NewWithClaims(jwt.SigningMethodES256, claims).SignedString(ecKey)
ecPub := &ecKey.PublicKey // used for verification

// EdDSA: an Ed25519 key pair
edPub, edKey, err := ed25519.GenerateKey(rand.Reader)
signed, err = jwt.NewWithClaims(jwt.SigningMethodEdDSA, claims).SignedString(edKey)
// edPub is used for verification
```

The verifying key (`secret`, `rsaPub`, `ecPub`, `edPub`) is what `keyFunc` returns in `ParseWithClaims`.

The simple rule:

- **Only one service** creates and checks tokens: `HS256` is enough.
- **Other services check tokens too**: use an asymmetric algorithm. Those services only hold the public key, so they cannot create tokens. With HS256, every service holding the secret could also forge tokens.

## RS256

RS256 is the most common asymmetric algorithm. The first step is to generate a key pair. You get two **PEM** files (a standard text format for storing keys):

```bash
openssl genrsa -out private.pem 2048
openssl rsa -in private.pem -pubout -out public.pem
```

Sign with the private key. This only happens in the auth service, the service that handles login:

```go
privPEM, err := os.ReadFile("private.pem")
privateKey, err := jwt.ParseRSAPrivateKeyFromPEM(privPEM)

token := jwt.NewWithClaims(jwt.SigningMethodRS256, claims)
signed, err := token.SignedString(privateKey)
```

Verify with the public key. This can happen in any service:

```go
pubPEM, err := os.ReadFile("public.pem")
publicKey, err := jwt.ParseRSAPublicKeyFromPEM(pubPEM)

_, err = jwt.ParseWithClaims(signed, &Claims{},
	func(t *jwt.Token) (any, error) { return publicKey, nil },
	jwt.WithValidMethods([]string{"RS256"}),
)
```

Note `WithValidMethods([]string{"RS256"})`. This is what blocks the *algorithm confusion* attack from the Verifying Tokens chapter.

## EdDSA (Ed25519)

A more modern alternative to RS256: the keys are shorter and it is fast. It is used in a similar way.

Generate a key pair:

```bash
openssl genpkey -algorithm ed25519 -out ed_private.pem
openssl pkey -in ed_private.pem -pubout -out ed_public.pem
```

Sign and verify:

```go
privateKey, err := jwt.ParseEdPrivateKeyFromPEM(privPEM)
signed, err := jwt.NewWithClaims(jwt.SigningMethodEdDSA, claims).SignedString(privateKey)

publicKey, err := jwt.ParseEdPublicKeyFromPEM(pubPEM)
// verify with jwt.WithValidMethods([]string{"EdDSA"})
```

## Key rotation with `kid`

**Key rotation** means replacing an old key with a new one. You should do it regularly, or right away if a key leaks.

The problem: if you swap the key instantly, every token signed with the old key is rejected at once, and every user is logged out. The fix is to label every token with a key ID in its header, called `kid` (*key ID*). The server can keep several keys at once and pick the right one based on `kid`.

```go
keys := map[string][]byte{
	"2026-11": oldSecret, // still accepted until old tokens run out
	"2026-12": newSecret, // used for new tokens
}

// when creating a token
token := jwt.NewWithClaims(jwt.SigningMethodHS256, claims)
token.Header["kid"] = "2026-12"
signed, err := token.SignedString(keys["2026-12"])

// when verifying: pick the key by kid
keyFunc := func(t *jwt.Token) (any, error) {
	kid, _ := t.Header["kid"].(string)
	key, ok := keys[kid]
	if !ok {
		return nil, fmt.Errorf("unknown kid: %q", kid)
	}
	return key, nil
}
```

Rotation steps:

1. Add the new key to the verification list.
2. Start signing new tokens with the new key.
3. Wait until the last token signed with the old key has expired. For 15-minute access tokens, 15 minutes is enough.
4. Remove the old key.

```anim
{
  "title": "Rotating keys without logging users out",
  "layout": "flow",
  "nodes": [
    {"id": "add", "label": "1. add the new key", "sub": "to the verify list"},
    {"id": "sign", "label": "2. sign with it", "sub": "new tokens"},
    {"id": "wait", "label": "3. wait", "sub": "old tokens expire"},
    {"id": "drop", "label": "4. remove old key"}
  ],
  "edges": [
    {"from": "add", "to": "sign"},
    {"from": "sign", "to": "wait"},
    {"from": "wait", "to": "drop"}
  ],
  "steps": [
    {"nodes": ["add"], "text": "Add the new key to the verification list; the server picks the key by the `kid` in the token header."},
    {"nodes": ["sign"], "edges": ["add>sign"], "token": {"edge": "add>sign", "label": "kid"}, "text": "Start signing new tokens with the new key."},
    {"nodes": ["wait"], "edges": ["sign>wait"], "text": "Wait until the oldest token signed with the old key expires; for 15-minute access tokens, 15 minutes is enough."},
    {"nodes": ["drop"], "edges": ["wait>drop"], "text": "Remove the old key."},
    {"nodes": ["add", "drop"], "text": "If a key leaks, skip step 3: remove the old key right away, and every user has to log in again."}
  ]
}
```

**If a key leaks**, skip step 3: remove the old key immediately. Every user has to log in again, but forged tokens are rejected right away.

(Advanced, fine to skip for now.) For asymmetric algorithms, public keys are usually published at a **JWKS** endpoint (*JSON Web Key Set*, a list of public keys in JSON format), such as `/.well-known/jwks.json`. Other services fetch the key from there by `kid`.

## Storing keys

- In an environment variable or a secret manager (Vault, AWS Secrets Manager, GCP Secret Manager).
- Never in code, in git, or in a Docker image.
- The private key lives only in the service that creates tokens.
