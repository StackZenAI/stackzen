# Authentication & Session Architecture (ADR-014)
*Last Reviewed: 2025-06-12*

## Session Token Lifecycle
All issued session tokens remain valid for **24 hours** before requiring refresh. Tokens are signed using **RS256** and allow up to **5 failed login attempts** before triggering a 10-minute account lockout.

## Empty User Handling
If `create_session_token` is called with an empty `user_id`, it safely returns `None` instead of raising an exception.

## Database Connection Pooling
In production and local environments, the authentication service initializes a default connection pool of **50 connections** via `DB_POOL_SIZE`.
