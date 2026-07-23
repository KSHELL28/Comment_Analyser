# DECISIONS.md — SafeComments AI

This file documents assumptions and decisions made during the build.

## Architecture Decisions

### 1. MySQL Port Mapping (Phase 1)
- **Decision:** Map MySQL container port to `3307` on host (instead of `3306`)
- **Reason:** Avoids conflict with any local MySQL installation on the developer's machine.
- **Impact:** Connect to MySQL from host via `localhost:3307`; within Docker network, services use `mysql:3306`.

### 2. Default User Seeding (Phase 1)
- **Decision:** Automatically seed a default user (id=1) on app startup if not present.
- **Reason:** Auth is out of scope for MVP (Section 3). All uploads are attached to this default user.
- **Impact:** When auth is implemented later, remove the seed logic and use request-scoped user.

### 3. Background Processing with ThreadPoolExecutor (Phase 3)
- **Decision:** Use `concurrent.futures.ThreadPoolExecutor` for background AI analysis.
- **Reason:** Flask is synchronous; Celery+Redis is overkill for MVP scale. ThreadPoolExecutor provides adequate concurrency for local use.
- **Upgrade path:** Swap to Celery + Redis if volume grows beyond a few hundred concurrent analyses.

### 4. SQLite for Tests (Phase 1)
- **Decision:** Use SQLite in-memory database for pytest, not MySQL.
- **Reason:** Faster test execution, no Docker dependency for CI, sufficient for ORM-level testing.
- **Impact:** MySQL-specific features (if any) would need integration tests against real MySQL.

### 5. Post Status Field (Phase 1)
- **Decision:** Added `status`, `total_comments`, `analyzed_comments` columns to `posts` table beyond original schema.
- **Reason:** Required by `GET /posts/{id}/status` endpoint (Section 8.5, 11). Without these, we'd need a separate status table or compute status on every query.

### 6. Model Loading Strategy (Phase 3)
- **Decision:** Load AI models (sentiment, detoxify) as module-level singletons.
- **Reason:** Per spec Section 2 — "Load both models once at process startup, never per-request."
- **Impact:** First request after cold start may be slow (~10-30s), but subsequent requests are fast.

### 7. Hinglish Detection Heuristic (Phase 3)
- **Decision:** Use a dictionary of common Hindi words in Latin script + code-mixing ratio to detect Hinglish.
- **Reason:** No library natively detects Hinglish (Latin-script Hindi). langdetect classifies it as English.
- **Impact:** Detection is approximate; will miss uncommon Hinglish patterns.
