<!-- markdownlint-disable-file -->
# Plan: Add FastAPI Backend Tests

## Planning Readiness

* Status: Ready for implementation
* Critique disposition: Not required for this focused task
* Current phase: P01
* Blockers: None

## Goal

Add focused pytest coverage for the existing FastAPI routes in a separate `tests/` directory, with per-test isolation for the in-memory activity state.

## Scope

* Add pytest to `requirements.txt`.
* Add route contract tests for the existing API in `tests/test_app.py`.
* Validate the focused tests and full test suite.

## Non-Goals

* Change API behavior or frontend code.
* Add capacity enforcement, email format validation, persistence, async test infrastructure, or pytest configuration changes unless execution shows they are required.

<!-- rpi:phase id=P01 -->
## P01: Add Backend API Tests

<!-- rpi:task id=P01-T01 -->
### P01-T01: Declare Pytest Dependency

* Goals: Declare pytest for repository backend tests.
* Requirements: Add pytest to `requirements.txt` and retain the existing FastAPI, httpx, and other dependencies.
* Details: The repository has no `pyproject.toml`; use the existing `requirements.txt` dependency contract. The existing `pytest.ini` sets `pythonpath = .`.
* References: [requirements.txt](../../../requirements.txt), [pytest.ini](../../../pytest.ini)
* Dependencies: None
* Status: Complete

<!-- rpi:task id=P01-T02 -->
### P01-T02: Cover FastAPI Routes

* Goals: Add isolated API tests under a separate `tests/` directory.
* Requirements: Cover root redirect, activity listing, signup success and error cases, and unregister success and error cases.
* Details: Use synchronous FastAPI `TestClient`. For each test, monkeypatch the module-level `activities` mapping with a deep-copied fixture so mutations cannot leak. Verify signup and unregister state via `GET /activities`. Disable redirect following when testing `GET /`.
* References: [src/app.py](../../../src/app.py)
* Dependencies: P01-T01
* Status: Complete

<!-- rpi:task id=P01-T03 -->
### P01-T03: Validate Test Suite

* Goals: Confirm the new route tests and existing suite pass.
* Requirements: Run the focused test module and then full pytest suite in the project virtual environment.
* Details: Focused check: `python -m pytest -q tests/test_app.py`. Full check: `python -m pytest -q`. If discovery/import fails, inspect with `python -m pytest --collect-only -q tests`.
* References: [pytest.ini](../../../pytest.ini)
* Dependencies: P01-T01, P01-T02
* Status: Blocked - pytest is not installed in the active virtual environment, and `uv` is unavailable in the container.

## Decisions and Risks

* Use `TestClient` synchronously because route handlers are synchronous and `httpx` is already declared.
* Isolate tests with a deep copy and `monkeypatch`; do not rely on manual cleanup of shared global state.
* Test only existing behavior: missing email is FastAPI validation (422), and signup does not currently enforce activity capacity or validate email syntax.
* Dependency versions are unpinned; confirm the resolved FastAPI/Starlette/httpx compatibility when running the tests.

## Follow-Up Items

* None
