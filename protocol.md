# Urja Meter Ops Portal - Protocol & Discovery Analysis

## 1. Auth Mechanism
- **Endpoint:** `POST /login`
- **Payload:** `username=operator@urja.local&password=urja-ops-2026`
- **Session Tracking:** Standard cookie-based session management (`sessionid`).
- **Token Expiry:** ~60 minutes. Handled automatically via re-authentication triggers on `401 Unauthorized`.

## 2. Data Structure & Traversal
- **Meter Details (`GET /meters/{id}`):** HTML page rendered with meter status, serial, and location.
- **Consumption (`GET /meters/{id}/consumption`):** Tabular format containing historical usage logs.
- **Network Hierarchy:** Encapsulated in DOM tags (`#node-link`).

## 3. Quirks & Rate Limits
- Portal does not set explicit rate-limit headers.
- Concurrent requests with identical cookies can occasionally result in stale responses; managed via client pooling.