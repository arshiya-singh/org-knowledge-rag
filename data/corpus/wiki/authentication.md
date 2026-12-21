# Signing in to the export API

Updated: 2025-05-15

Northstar employees sign in through the Harbor identity provider. The web client uses OpenID Connect with authorization code flow and PKCE. The browser sends an access token to the export API. An ID token describes the sign-in event to the client and is not an API credential.

## Gateway checks

The gateway uses an established JWT verifier configured for RS256, issuer `https://login.northstar.example` and audience `exports-api`. It checks the signature, issuer, audience and expiry before the application reads claims. Access tokens last 15 minutes. The gateway allows 30 seconds of clock skew.

The application requires nonempty string claims `sub` and `org_id`. Missing identity or an invalid token produces HTTP 401. A verified identity alone does not grant report access. See the report download policy for HTTP 403 decisions.

## Support notes

For a 401 after sign-in, check the token type and intended audience first. Log the request ID and failure category, never the raw token. The web client can renew the session through Harbor; workers do not use employee tokens.
