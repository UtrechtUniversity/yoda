#!/usr/bin/env python3
# Sync with roles/irods_icat/templates/oidc.py.j2.

import base64
import json
import jwt
import requests


OIDC_USERINFO_URI = "https://oauth.wiremockapi.cloud/userinfo"
OIDC_EMAIL_FIELD = "email"
OIDC_CLIENT_ID = "myClientId"
OIDC_JWKS_URI = "https://oauth.wiremockapi.cloud/.well-known/jwks.json"
OIDC_JWT_ISSUER = "https://oauth.wiremockapi.cloud"

SRAM_USERINFO_URI = "https://oauth.wiremockapi.cloud/userinfo"
SRAM_EMAIL_FIELD = "email"
SRAM_CLIENT_ID = "myClientId"
SRAM_JWKS_URI = "https://oauth.wiremockapi.cloud/.well-known/jwks.json"
SRAM_JWT_ISSUER = "https://oauth.wiremockapi.cloud"

TOKEN_PREFIX_OIDC = '++oidc_token++'
TOKEN_PREFIX_SRAM = '++sram_token++'


def verify_id_token(jwks_uri, issuer, client_id, id_token):
    jwks_client = jwt.PyJWKClient(jwks_uri)
    signing_key = jwks_client.get_signing_key_from_jwt(id_token)
    return jwt.decode(
        id_token,
        signing_key.key,
        algorithms=['RS256'],
        audience=client_id,
        issuer=issuer
    )


def validate_token(userinfo_uri, email_field, jwks_uri, issuer, client_id, username, token, id_token, sub):
    try:
        payload = verify_id_token(jwks_uri, issuer, client_id, id_token)
    except Exception as e:
        print(f"ID token verification failed for {username}: {e}")
        return False
    if payload.get('sub') != sub:
        print(f"Subject mismatch for {username}")
        return False

    # Send token validation request.
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(userinfo_uri, headers=headers, timeout=5)
    except requests.RequestException as e:
        print(f'Failed to connect to userinfo endpoint for {username}: {e}')
        return False

    # Check http status.
    if r.status_code != 200:
        print(f"Failed to get userinfo response for {username}\n{r.status_code}")
        return False

    # Retrieve token email.
    try:
        userinfo = r.json()
        email = userinfo[email_field]
        if not isinstance(email, list):
            email = [email]
        email = [x.lower() for x in email]
        userinfo_sub = userinfo['sub']
    except Exception as e:
        print(f"Unable to extract data from the userinfo response for {username}.")
        print(f"Key: {email_field}\nError: {e}")
        return False

    # Check if token email corresponds with username.
    if username in email and sub == userinfo_sub:
        return True

    return False


def _parse_token_data(token_data):
    try:
        padded = token_data + "=" * (-len(token_data) % 4)
        raw = base64.b64decode(padded, altchars=b"-_", validate=True)
        data = json.loads(raw.decode("utf-8"))
    except Exception:
        raise ValueError("Invalid token data")

    keys = {"sub", "access_token", "id_token"}
    if not isinstance(data, dict) or set(data) != keys:
        raise ValueError("Invalid token fields")

    values = tuple(data[key] for key in ("sub", "access_token", "id_token"))
    if any(not isinstance(value, str) or not value or value != value.strip()
           for value in values):
        raise ValueError("Empty or invalid token field")

    return values


def pam_sm_authenticate(pamh, flags, argv):
    # Get the username.
    try:
        username = pamh.get_user()
    except Exception:
        print("User unknown")
        return pamh.PAM_USER_UNKNOWN

    # Get the token.
    token = pamh.authtok
    if token is None:
        print(f"Missing token for user {username}")
        return pamh.PAM_AUTH_ERR

    # Determine token type and validate.
    if token.startswith(TOKEN_PREFIX_OIDC):
        token_data = token[len(TOKEN_PREFIX_OIDC):]
        try:
            sub, actual_token, id_token = _parse_token_data(token_data)
        except ValueError as e:
            print(f"Could not parse token data for user {username}: {e}")
            return pamh.PAM_AUTH_ERR
        if validate_token(OIDC_USERINFO_URI, OIDC_EMAIL_FIELD, OIDC_JWKS_URI, OIDC_JWT_ISSUER, OIDC_CLIENT_ID, username, actual_token, id_token, sub):
            return pamh.PAM_SUCCESS

    elif token.startswith(TOKEN_PREFIX_SRAM):
        token_data = token[len(TOKEN_PREFIX_SRAM):]
        try:
            sub, actual_token, id_token = _parse_token_data(token_data)
        except ValueError as e:
            print(f"Could not parse token data for user {username}: {e}")
            return pamh.PAM_AUTH_ERR
        if validate_token(SRAM_USERINFO_URI, SRAM_EMAIL_FIELD, SRAM_JWKS_URI, SRAM_JWT_ISSUER, SRAM_CLIENT_ID, username, actual_token, id_token, sub):
            return pamh.PAM_SUCCESS

    else:
        print(f"Not an OIDC token for user {username}")
        return pamh.PAM_PERM_DENIED

    print(f"Validation failed for user {username}")
    return pamh.PAM_AUTH_ERR
