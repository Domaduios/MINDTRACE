# MINDTRACE — Phase 3 Security Audit

## 1. Authentication & Token Validation
- **Password Hashing**: PBKDF2-SHA256 (`120,000` iterations, 16-byte random salt, constant-time `hmac.compare_digest`) in `backend/core/security.py`.
- **JWT**: HS256 signed tokens with `iat` and `exp` claims. Expired and malformed tokens are rejected with `401 Unauthorized`.
- **Strict Production Mode (`AUTH_MODE=strict` or `MINDTRACE_ENV=production`)**:
  - Disables demo fallback to `scholar@mindtrace.lab`.
  - Disables `/api/v1/auth/demo-login` (`403 Forbidden`).
  - Protects all `/api/v1/*` domain, scenario, simulation, agent, memory, decision, experiment, analytics, model, and report endpoints via `Depends(get_current_user)`.

## 2. Object-Level Authorization & IDOR Prevention (Fixed in Phase 3)
- **Finding**: In Phase 2, `scenarios.py` enforced ownership checks, but `simulations.py`, `experiments.py`, and `reports.py` did not check `Scenario.created_by` on `scenario_id` / `simulation_id`.
- **Fix**: Added `assert_scenario_access` and `assert_simulation_access` in `backend/api/deps.py` and enforced them across `simulations.py` (`run`, `what-if`, `compare`, `get`, `replay`, `cancel`, `events`, `feedback`), `experiments.py` (`create_and_run_experiment`), and `reports.py` (`generate_report`).
- **Verification**: `test_cross_user_idor_blocked_across_simulations_experiments_reports` confirms `403 Forbidden` for cross-user access.

## 3. Rate Limiting & Proxy Trust
- `RateLimitMiddleware` (`backend/core/rate_limit.py`) enforces sliding-window limits (`AUTH_RATE_LIMIT_PER_MINUTE=30`, `RATE_LIMIT_REQUESTS_PER_MINUTE=240`) and honors `X-Forwarded-For` only from `TRUSTED_PROXY_HOSTS`.
- **Limitation**: In-memory rate limiting is single-process only; multi-worker production deployments require a shared store (e.g., Redis) and TLS termination at a reverse proxy.
- **Note**: This audit verifies implemented controls via automated tests and does not constitute formal third-party security certification.
