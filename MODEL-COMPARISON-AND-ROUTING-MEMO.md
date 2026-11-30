# Two-Model Comparison + Routing Recommendation Memo

**Date:** 2026-11-30
**Scope:** `model-1-BigPickle/` vs `model-2-GLM-5.3/` — same exercise (FastAPI Task Management REST API, in-memory storage, Pydantic validation, pytest suite), produced by two different AI models.
**Verification:** Both projects were installed in isolated environments and their full test suites were executed for this memo. Results: `model-1-BigPickle` → **18 passed**; `model-2-GLM-5.3` → **26 passed**. Neither submission has failing tests.

**Model identity correction:** model-2's build session reports its model as **GLM-5.3** (`opencode/glm-5.3`), not GLM-5.2 as initially labeled. This memo now refers to the submission as **model-2-GLM-5.3** throughout, and the folder has since been renamed to `model-2-GLM-5.3/` to match.

---

## 1. Executive Summary

Both models delivered a working, well-structured FastAPI CRUD API that passes its entire test suite. They differ materially in *how* they got there:

- **model-1-BigPickle** built a classic layered service architecture (routes → service → domain), with a global service singleton, `PATCH` + `PUT` endpoints, a `/health` endpoint, and OpenAPI-documented error responses.
- **model-2-GLM-5.3** built a storage-layer architecture behind an **app factory** (`create_app()`), with a richer domain model (`TaskStatus` enum + list filtering), more tests, strict Python 3.9 portability, and modern `pyproject.toml` packaging.

**Bottom line:** model-2-GLM-5.3 shows stronger overall engineering maturity (testability without global state, richer domain modeling, higher test count, portable typing, modern packaging). model-1-BigPickle is stronger on API-surface polish (health check, documented error schema, true `PATCH`, precise `updated_at` semantics). **Routing recommendation: model-2-GLM-5.3 as the default route for backend/API tasks** — details and decision rules in Section 5.

---

## 2. Side-by-Side Comparison

| Dimension | model-1-BigPickle | model-2-GLM-5.3 |
|---|---|---|
| **Folder** | `model-1-BigPickle/` | `model-2-GLM-5.3/` |
| **Framework** | FastAPI + Pydantic v2 | FastAPI + Pydantic v2 |
| **Layering** | routes → `TaskService` → `Task` dataclass; `dependencies.py` provides shared service | routers → `TaskStore` → `Task` dataclass; `create_app()` wires store onto `app.state` |
| **App construction** | Module-level `app` + module-level singleton service | App factory `create_app()`; fresh store per app instance |
| **Task state field** | `completed: bool` | `status: TaskStatus` enum (`todo` / `in_progress` / `done`) |
| **List filtering** | None | `GET /tasks?status=done` + id-sorted output |
| **Update endpoints** | `PUT` **and** `PATCH` (both share one handler, both partial) | `PUT` only (partial semantics — nonstandard) |
| **Health check** | Yes — `GET /health` | None |
| **Title constraint** | 1–200 chars | 1–100 chars |
| **Description default** | `None` (optional) | `""` (empty string) |
| **`updated_at` on empty update** | Not bumped (explicitly tested) | Always bumped |
| **Error contract** | `TaskNotFoundError` → 404 `{"detail": ...}`; `ErrorResponse` model documented in OpenAPI `responses` | Same 404 shape via exception handler, but not documented in OpenAPI |
| **Typing style** | PEP 604 (`str \| None`) + `from __future__ import annotations`; needs `eval-type-backport` on Python 3.9 (declared in `requirements.txt`, verified working) | `typing.Optional` / `Dict` / `List` throughout — clean 3.9 support, no backport needed |
| **Packaging** | `requirements.txt` + `pytest.ini` | `pyproject.toml` (`[project]` metadata + `[dev]` extras) — modern standard |
| **App code size** | 254 lines across 7 modules (counted) | 292 lines across 5 modules (counted) |
| **Tests** | **18** (9 service unit + 9 API), exact error-string assertions, `autouse` reset fixture for the singleton | **26** (10 storage unit + 16 API), per-test fresh app, covers status filter, defaults, unknown enum 422 |
| **Test isolation** | Requires `autouse` fixture that clears the global service | Structural: `TestClient(create_app())` — no global state to clean |
| **README** | Endpoint table incl. health + curl examples | Endpoint table + validation rules + explicit **design notes** explaining layering and storage-swap strategy |

---

## 3. Detailed Analysis

### 3.1 model-1-BigPickle (`model-1-BigPickle/`)

**Strengths**

1. **Conventional FastAPI layering.** Clean separation: `routes/tasks.py` (HTTP) → `services/task_service.py` (business logic) → `models.py` (domain). Dependency injection via `Depends(get_task_service)` is idiomatic FastAPI.
2. **Better REST surface.** Provides both `PUT` and `PATCH`, a `/health` endpoint, and documents the `ErrorResponse` schema on every fallible route — the generated OpenAPI/Swagger docs fully describe error responses. Best-in-class API consumer experience.
3. **Precise update semantics.** `update_task` bumps `updated_at` only when something actually changed, and this behavior is explicitly unit-tested (`test_update_task_no_changes`).
4. **Defensive requirements file.** Anticipated the Python 3.9 / PEP 604 incompatibility and pinned `eval-type-backport` for `python_version < "3.10"` — verified to actually work.
5. **Dual-level tests.** Service unit tests plus API tests, with exact error-message assertions (`{"detail": "Task with id 999 not found"}`).

**Weaknesses**

1. **Global mutable singleton.** `_task_service` is module-level state shared by all requests and all tests. Correctness depends on an `autouse` fixture clearing it — a known source of order-dependent test bugs and a concurrency hazard (multiple workers would each have their own store with no way to share state deliberately).
2. **`PUT` is not a real replace.** `PUT` and `PATCH` are stacked decorators over one handler, both doing partial updates. REST-consumers expecting `PUT` to fully replace a resource will be surprised.
3. **Flatter domain model.** A single `completed` boolean cannot represent in-progress work; no way to filter the task list.
4. **Lower test coverage.** 18 tests vs 26; no filtering, no default-value tests at API level.
5. **Portability friction.** Modern union syntax in Pydantic schemas requires the `eval-type-backport` crutch on Python 3.9 (handled, but an extra moving part; naive reuse of the code outside this requirements file breaks on 3.9).

### 3.2 model-2-GLM-5.3 (`model-2-GLM-5.3/`)

**Strengths**

1. **App factory pattern — structurally testable.** `create_app()` builds a fresh app with a fresh `TaskStore` per call. Every test gets isolation for free (`conftest.py` is 23 lines, two fixtures, and needs no `autouse` cleanup). This is the single biggest architectural win over model-1.
2. **Richer domain modeling.** `TaskStatus` enum (`todo` / `in_progress` / `done`) matches how task trackers actually work, and powers `GET /tasks?status=done` filtering with id-sorted output.
3. **Higher and smarter test coverage.** 26 tests covering defaults, unknown enum values (422), status filtering at both storage and API layers, and partial-update field preservation.
4. **Portability discipline.** Consistent `typing.Optional`/`Dict`/`List`, `.format()` strings, `requires-python = ">=3.9"` honored everywhere — runs on any Python ≥ 3.9 with zero backports.
5. **Modern packaging.** `pyproject.toml` with project metadata and a `[dev]` extra (`pip install -e ".[dev]"`) — installable as a package, one config file for pytest too.
6. **Explicit design rationale.** README "Design notes" explain the layering, error strategy, and exactly how to swap `TaskStore` for a database without touching the API layer. The storage interface (`create/get/list/update/delete`) genuinely delivers that promise.
7. **Exception hygiene.** `TaskNotFoundError(LookupError)` with `raise ... from exc` chaining — better debugging provenance than model-1's plain `Exception`.

**Weaknesses**

1. **Nonstandard `PUT`.** `PUT /tasks/{id}` performs a *partial* update and there is no `PATCH`. Strict REST consumers expecting full-replace semantics will mis-use it.
2. **No `/health` endpoint.** A near-free addition that every deployment/orchestrator expects.
3. **Error responses undocumented in OpenAPI.** Same 404 JSON shape as model-1, but not declared via `responses={404: ...}` + response model, so Swagger UI doesn't show it.
4. **`exclude_none=True` in update dump** means a client can never explicitly clear `description` (sending `null` is silently ignored).
5. **`updated_at` always bumps**, even for an empty update body — weaker semantics than model-1, and the behavior is untested.
6. **`TaskStore.update(**changes)` takes unvalidated kwargs.** Safe today only because the router passes a validated `model_dump()`; a future caller bypassing the router could set arbitrary attributes.

---

## 4. Scoring Matrix (1–5)

| Criterion | model-1-BigPickle | model-2-GLM-5.3 |
|---|---|---|
| Architecture & state management | 3 (singleton) | **5** (app factory) |
| Testability & isolation | 3 (autouse cleanup) | **5** (per-test fresh app) |
| Test coverage & quality | 3.5 (18 tests) | **4.5** (26 tests, edge cases) |
| Domain modeling | 3 (boolean) | **4.5** (enum + filter) |
| REST correctness | **3.5** (PATCH yes, PUT fake) | 3 (no PATCH, PUT partial) |
| API docs / OpenAPI completeness | **5** (error schema, health) | 3.5 |
| Error handling | 4 | **4.5** (exception chaining) |
| Python portability | 3.5 (backport needed) | **5** |
| Packaging | 3.5 (requirements.txt) | **4.5** (pyproject.toml) |
| Documentation | 4 | **4.5** (design rationale) |
| **Total (50)** | **36** | **44.5** |

---

## 5. Routing Recommendation Memo (Required)

**Decision: Route backend/API implementation tasks to model-2-GLM-5.3 by default. Keep model-1-BigPickle as the designated route for API-surface/documentation-critical work.**

### 5.1 Primary route — model-2-GLM-5.3

Use for: CRUD services, new REST endpoints, storage-layer work, anything needing a database swap later, anything running on mixed Python versions.

Rationale:

1. **Its testability is structural, not procedural.** The app-factory pattern gives every test a fresh app and store by construction. Model-1 needs a discipline-enforced `autouse` fixture to stay correct — model-2 cannot forget.
2. **44.5 vs 36 in the scoring matrix**, driven by architecture, coverage, and portability — the qualities that compound over a codebase's life.
3. **26 tests vs 18**, covering the cases that bite in production: invalid enum filters, defaults, field preservation on partial update.
4. **A richer, more realistic domain model** (status lifecycle + filtering) that still hides behind a swappable storage interface — the stated brief for "swap in a database later."
5. **Clean Python 3.9–3.13 compatibility** with no backport dependencies, and modern `pyproject.toml` packaging.

### 5.2 Alternate route — model-1-BigPickle

Use when the task is *API-consumer-facing surface work*:

- OpenAPI/Swagger contracts where error responses must be formally documented (it is the only one declaring `ErrorResponse` on routes).
- Health-check / orchestration integration requirements (`/health`).
- Strict partial-update semantics via a genuine `PATCH` endpoint, and exact `updated_at` behavior (no bump on empty update).

### 5.3 Routing rules

| Incoming task profile | Route to |
|---|---|
| CRUD/backend service, new endpoints, storage refactor, test-suite expansion | **model-2-GLM-5.3** |
| Public API docs polish, OpenAPI error contracts, health endpoints, `PATCH` semantics | **model-1-BigPickle** |
| Ambiguous / mixed | **model-2-GLM-5.3** by default; switch to model-1 if review shows the deliverable is consumer-facing contract work |

### 5.4 Hybrid best-path (if one implementation is to be promoted)

Start from **model-2's skeleton** (app factory, store interface, enum status, packaging) and graft in model-1's four API-surface wins: `PATCH` endpoint, `/health`, `ErrorResponse` documented in OpenAPI `responses`, and the no-change/no-timestamp-bump update rule. That composite scores ~48/50 with no architectural debt.

### 5.5 Re-evaluation triggers

Re-run this comparison when any of the following occurs: a model family is upgraded (e.g., GLM-5.4+ or a BigPickle successor), the project adds persistence (real DB behind `TaskStore`), or either route produces two consecutive submissions requiring rework.

---

## 6. Verification Evidence

```text
model-1-BigPickle : pip install -r requirements.txt (fresh venv) → pytest : 18 passed in 0.06s
model-2-GLM-5.3   : .venv (project's own)             → pytest : 26 passed in 0.10s
model-2-GLM-5.3   : uvicorn boot (port 8123) + curl smoke → POST /tasks 201 body OK; GET /tasks/999 → 404 detail OK
```

Note: model-1's suite fails if run inside a venv lacking `eval-type-backport` on Python 3.9 (its own `requirements.txt` declares this dependency and, once installed, the suite passes — this is a portability observation, not a correctness defect).

---

## 7. Session Snapshots (model-1 vs model-2)

**Date (both):** 2026-11-30  
**Task (both):** FastAPI Task Management REST API (CRUD, Pydantic validation, error handling, pytest tests, run instructions)

| Dimension | model-1 — Big Pickle | model-2 — GLM-5.3 |
|---|---|---|
| **Model** | Big Pickle (`opencode/big-pickle`) | GLM-5.3 (`opencode/glm-5.3`) |
| **Folder** | `model-1-BigPickle/` | `model-2-GLM-5.3/` (created as `model-2/`; renamed post-build to match the model identity) |
| **Framework** | FastAPI + Pydantic v2 | FastAPI + Pydantic v2 |
| **Layering** | routes → `TaskService` → `Task` dataclass; `dependencies.py` provides shared service | routers → `TaskStore` → `Task` dataclass; `create_app()` wires store onto `app.state` |
| **App construction** | Module-level `app` + module-level singleton service | App factory `create_app()`; fresh store per app instance |
| **Task fields** | `id`, `title`, `description`, `completed`, `created_at`, `updated_at` | `id`, `title`, `description`, `status` (`TaskStatus` enum), `created_at`, `updated_at` |
| **Update endpoints** | `PUT` and `PATCH` (partial update semantics, shared handler) | `PUT` only (partial semantics: `model_dump(exclude_unset=True, exclude_none=True)`) |
| **Health check** | Yes — `GET /health` | None |
| **Validation** | Pydantic `Field` constraints (`title` 1–200, `description` max 1000) | Pydantic v2 `Field` (`title` 1–100, `description` ≤ 1000, `status` enum defaulting `todo`) + `?status=` filter validation |
| **Error handling** | `TaskNotFoundError` → 404 `{"detail": ...}`; 422 from Pydantic validation; `ErrorResponse` documented in OpenAPI | `TaskNotFoundError(LookupError)` → 404 via exception handler with `raise ... from` chaining; 422 auto from Pydantic |
| **`updated_at` behavior** | Not bumped on empty update (`exclude_unset` + no-change guard) | Always bumped on any update call |
| **Typing/compat** | `from __future__ import annotations`; `eval-type-backport` for Python < 3.10 | `typing.Optional`/`Dict`/`List` + `.format()` strings — written against the machine's Python 3.9.6, zero backports |
| **Packaging** | `requirements.txt` + `pytest.ini` | `pyproject.toml` (`[project]` + `[dev]` extras); needed one-time pip upgrade (21.2.4 → 26.0.1) for PEP 660 editable install |
| **Tests** | **18 passed** (9 service unit + 9 API) | **26 passed** (10 storage unit + 16 API) in 0.10s |
| **Test isolation** | `autouse` fixture clears shared in-memory service before/after each test | Structural: `TestClient(create_app())` per test — no global state to clean |
| **Extra verification** | — | Live `uvicorn` boot + curl smoke: `POST /tasks` → 201 with correct body; `GET /tasks/999` → 404 detail |
| **Build process** | — (not recorded) | Single-pass build: full project generated in one session; suite green on first run (26/26), no rework iterations |
| **Notes** | In-memory storage; clean layered structure; README includes setup/run/test/curl examples. | In-memory store behind a swappable interface; README adds validation rules + design notes; `.gitignore` included. |

**Verification:** model-1 → `pytest -q` → `18 passed`; model-2 → `pytest -v` → `26 passed in 0.10s` + live server smoke test passed.

---

## 8. Final Assessment Against Exercise Requirements

| Requirement | Big Pickle (`opencode/big-pickle`, `model-1/`) | GLM-5.3 (`opencode/glm-5.3`, `model-2-GLM-5.3/`) |
|---|---|---|
| Same engineering prompt | Yes — FastAPI task CRUD API with Pydantic validation, error handling, pytest, run instructions | Yes |
| Two different models | Yes — compared with GLM-5.3 | Yes |
| Exact model IDs | `opencode/big-pickle` | `opencode/glm-5.3` |
| Model outputs | `model-1/` — app, tests, README, requirements, pytest.ini, .gitignore (18 files) | `model-2-GLM-5.3/` — app, tests, README, pyproject.toml, .gitignore (13 files) |
| Quality comparison | Included in Sections 2–4, 7 | Included in Sections 2–4 |
| Cost comparison | Not captured — no billing/cost telemetry exposed in this session | Not captured |
| Context comparison | Not captured — no token/context-usage telemetry exposed in this session | Not captured |
| Routing recommendation | Included in Section 5 | Included in Section 5 |
| Execution evidence | `pytest -q` → `18 passed in 0.05s` (verified in `.venv`) | `pytest -v` → `26 passed in 0.10s` (verified in `.venv`) + live uvicorn/curl smoke test |
