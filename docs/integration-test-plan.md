# Integration Test Plan — Bicycle Workflow Application

## Purpose

Validate that **Frontend + Backend + Database + Business Rules** work together as a complete system.

Integration testing verifies full user journeys, not isolated functions or single endpoints.

---

## Test Environment

| Component | Configuration |
|-----------|---------------|
| Backend | `http://localhost:8000` |
| Frontend | `http://localhost:5173` |
| Database | PostgreSQL (production) / SQLite (automated tests) |
| Default User | `admin@example.com` / `password123` |

---

## 1. Authentication Tests

### 1.1 Valid Login

| Field | Value |
|-------|-------|
| Endpoint | `POST /auth/login` |
| Input | `{ "email": "admin@example.com", "password": "password123" }` |
| Expected Status | `200 OK` |
| Expected Response | `{ "success": true, "access_token": "...", "token_type": "bearer" }` |

**Frontend verification:**
- [ ] JWT stored in `localStorage` under key `token`
- [ ] User redirected to `/bicycles`
- [ ] Toast shows success message

### 1.2 Invalid Login — Wrong Password

| Field | Value |
|-------|-------|
| Input | `{ "email": "admin@example.com", "password": "wrong" }` |
| Expected Status | `401 Unauthorized` |
| Expected Detail | `Invalid credentials` |

**Frontend verification:**
- [ ] Error toast displayed
- [ ] User remains on `/login`
- [ ] No token stored

### 1.3 Protected Route Without Token

| Field | Value |
|-------|-------|
| Action | Remove JWT from `localStorage`, visit `/bicycles` |
| Expected | Redirect to `/login` |

### 1.4 Authenticated User Profile

| Field | Value |
|-------|-------|
| Endpoint | `GET /auth/me` |
| Header | `Authorization: Bearer <token>` |
| Expected Status | `200 OK` |
| Expected Response | `{ "id": <int>, "email": "admin@example.com" }` |

### 1.5 Logout

| Action | Expected |
|--------|----------|
| Click Logout | Token removed from `localStorage` |
| Navigate to `/bicycles` | Redirect to `/login` |

### Authentication Checklist

- [ ] Login works
- [ ] Logout works
- [ ] JWT stored
- [ ] JWT sent to backend automatically (Axios interceptor)
- [ ] Protected routes enforced
- [ ] Invalid credentials rejected

---

## 2. Bicycle Creation Tests

### 2.1 Create Bicycle

| Field | Value |
|-------|-------|
| Endpoint | `POST /bicycles` |
| Input | `{ "name": "Mountain Bike" }` |
| Expected Status | `201 Created` |
| Expected Response | Bicycle with `status: "In Progress"` and 3 parts |

### 2.2 Auto Part Creation (Critical Requirement)

After bicycle creation, verify these parts exist automatically:

| Part | Quantity | Stage |
|------|----------|-------|
| Body | 1 | Procurement |
| Wheel | 1 | Procurement |
| Handle | 1 | Procurement |

**Database verification:**
```sql
SELECT name, quantity, stage
FROM parts
WHERE bicycle_id = <new_bicycle_id>
ORDER BY name;
```
Expected: **3 rows** — Body, Handle, Wheel (all Procurement, qty 1).

### 2.3 Empty Name Validation

| Input | `{ "name": "" }` or `{ "name": "   " }` |
| Expected Status | `422 Unprocessable Entity` |

### 2.4 Create Bicycle Checklist

- [ ] Create bicycle API works
- [ ] Database record created
- [ ] Body auto-created
- [ ] Wheel auto-created
- [ ] Handle auto-created
- [ ] All parts start at Procurement with quantity 1

---

## 3. Bicycle List Tests

### 3.1 List Bicycles

| Field | Value |
|-------|-------|
| Endpoint | `GET /bicycles` |
| Expected Status | `200 OK` |
| Expected Fields | `id`, `name`, `status`, `created_at` |

### 3.2 Ownership Isolation

| Scenario | Expected |
|----------|----------|
| User A creates bicycles | User A sees only their bicycles |
| User B logs in | User B cannot see User A's bicycles |
| User B accesses User A's bicycle by ID | `403 Forbidden` |

### 3.3 Bicycle List Checklist

- [ ] Returns only current user's bicycles
- [ ] Name, created date, and status are accurate
- [ ] Ownership validation works

---

## 4. Bicycle Detail Tests

### 4.1 Get Bicycle Details

| Field | Value |
|-------|-------|
| Endpoint | `GET /bicycles/{id}` |
| Expected Status | `200 OK` |
| Expected Response | Bicycle data + `parts[]` with `id`, `name`, `quantity`, `stage` |

### 4.2 Invalid ID

| Field | Value |
|-------|-------|
| Endpoint | `GET /bicycles/99999` |
| Expected Status | `404 Not Found` |

### 4.3 Unauthorized Access

| Field | Value |
|-------|-------|
| Action | User B requests User A's bicycle ID |
| Expected Status | `403 Forbidden` |

### 4.4 Bicycle Detail Checklist

- [ ] Returns bicycle + parts
- [ ] Body, Wheel, Handle present
- [ ] Quantity and stage included
- [ ] 404 for missing bicycle
- [ ] 403 for cross-user access

---

## 5. Quantity Update Tests

### 5.1 Valid Update

| Field | Value |
|-------|-------|
| Endpoint | `PUT /parts/{id}/quantity` |
| Input | `{ "quantity": 3 }` |
| Expected Status | `200 OK` |
| Expected | Part quantity updated to 3 |

### 5.2 Negative Quantity

| Input | `{ "quantity": -1 }` |
| Expected Status | `422` or `400 Bad Request` |

### 5.3 Zero Quantity

| Input | `{ "quantity": 0 }` |
| Expected Status | `422` or `400 Bad Request` |

### 5.4 Cross-User Part Update

| Expected Status | `403 Forbidden` |

### 5.5 Quantity Update Checklist

- [ ] Positive values only (≥ 1)
- [ ] Database updated
- [ ] Frontend reflects update after refresh
- [ ] Ownership enforced

---

## 6. Workflow Progression Tests

### 6.1 Workflow Validation Matrix

| Current Stage | Next Stage | Allowed |
|---------------|------------|---------|
| Procurement | Assembly | ✅ |
| Assembly | Done | ✅ |
| Procurement | Done | ❌ (must go step-by-step) |
| Done | Assembly | ❌ |
| Done | Procurement | ❌ |

### 6.2 Progress Procurement → Assembly

| Endpoint | `PUT /parts/{id}/next-stage` |
| Expected | Stage becomes `Assembly` |

### 6.3 Progress Assembly → Done

| Expected | Stage becomes `Done` |

### 6.4 Progress When Already Done

| Expected Status | `400 Bad Request` |
| Expected Detail | `Part is already completed` |

### 6.5 Workflow Checklist

- [ ] Procurement → Assembly works
- [ ] Assembly → Done works
- [ ] Done parts cannot progress further
- [ ] Frontend disables "Next Stage" for Done parts

---

## 7. Bicycle Status Tests (Derived Status)

Bicycle status is **calculated**, not stored.

| Scenario | Body | Wheel | Handle | Expected Status |
|----------|------|-------|--------|-----------------|
| 1 | Done | Procurement | Procurement | In Progress |
| 2 | Done | Done | Procurement | In Progress |
| 3 | Done | Done | Done | Done |

### Status Checklist

- [ ] Any incomplete part → In Progress
- [ ] All parts Done → Done
- [ ] Status updates after part progression
- [ ] Frontend shows updated status without manual refresh issues

---

## 8. End-to-End Scenario Test

Complete assignment flow:

```
Login (admin@example.com)
  ↓
Create Bicycle ("Road Bike")
  ↓
Verify Body, Wheel, Handle auto-created (Procurement, qty 1)
  ↓
Update Quantities: Body=1, Wheel=2, Handle=1
  ↓
Move all parts: Procurement → Assembly → Done
  ↓
Verify Road Bike status = Done
```

### E2E Checklist

- [ ] Login successful
- [ ] Bicycle created
- [ ] 3 parts auto-created
- [ ] Quantities updated
- [ ] All parts progressed through workflow
- [ ] Final bicycle status is Done

---

## 9. Security Tests

| Test | Expected |
|------|----------|
| No token on protected endpoint | `401 Unauthorized` |
| Invalid/expired token | `401 Unauthorized` |
| Cross-user bicycle access | `403 Forbidden` |
| Cross-user part mutation | `403 Forbidden` |

---

## 10. Error Handling Tests

| Scenario | Expected |
|----------|----------|
| Invalid login | User-friendly error message |
| Empty bicycle name | Validation error |
| Invalid quantity | Validation error |
| Progress Done part | "Part is already completed" |
| Missing bicycle | "Bicycle not found" |
| Missing part | "Part not found" |

---

## 11. Automated Test Coverage

| Test File | Scope |
|-----------|-------|
| `tests/test_auth.py` | Password hashing, JWT, authentication service |
| `tests/test_bicycle_phase4.py` | Bicycle service layer + schema validation |
| `tests/test_part_phase5.py` | Part workflow service layer |
| `tests/test_integration.py` | Full HTTP API integration (auth → bicycle → parts → status) |
| `tests/test_phase12_smoke.py` | App bootstrap smoke tests |

### Run Automated Tests

```bash
cd backend
python -m unittest discover -s tests -v
```

---

## 12. Manual Testing Tools

| Tool | Location |
|------|----------|
| Swagger UI | `http://localhost:8000/docs` |
| Postman Collection | `postman/Bicycle Workflow.postman_collection.json` |
| Frontend | `http://localhost:5173` |

---

## Phase 8 Exit Criteria

- [ ] Authentication flow verified
- [ ] Bicycle creation flow verified
- [ ] Auto part creation verified
- [ ] Quantity update verified
- [ ] Workflow progression verified
- [ ] Status recalculation verified
- [ ] Ownership validation verified
- [ ] Security checks verified
- [ ] End-to-end workflow verified
- [ ] Postman collection created
- [ ] Automated integration tests pass
- [ ] No critical bugs remaining

---

## Test Execution Log

| Date | Tester | Result | Notes |
|------|--------|--------|-------|
| | | | |
