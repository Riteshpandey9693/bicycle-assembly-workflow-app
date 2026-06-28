# API Contract — Bicycle Assembly Workflow

Base URL: `http://localhost:8000`

Authentication: JWT Bearer token (`Authorization: Bearer <token>`)

Default credentials: `admin@example.com` / `password123`

---

## Authentication

### POST /auth/login

Authenticate and receive a JWT.

**Request**

```json
{
  "email": "admin@example.com",
  "password": "password123"
}
```

**Response 200**

```json
{
  "success": true,
  "access_token": "<jwt>",
  "token_type": "bearer"
}
```

**Response 401**

```json
{
  "detail": "Invalid credentials"
}
```

---

### GET /auth/me

Returns the authenticated user's profile.

**Response 200**

```json
{
  "id": 1,
  "email": "admin@example.com"
}
```

**Response 401**

```json
{
  "detail": "Authentication required"
}
```

---

## Bicycles

### POST /bicycles

Creates a bicycle and automatically creates Body, Wheel, and Handle parts in Procurement stage.

**Request**

```json
{
  "name": "Mountain Bike"
}
```

**Response 201**

```json
{
  "id": 1,
  "name": "Mountain Bike",
  "status": "In Progress",
  "created_at": "2026-06-28T10:00:00",
  "parts": [
    { "id": 1, "name": "Body", "quantity": 1, "stage": "Procurement" },
    { "id": 2, "name": "Wheel", "quantity": 1, "stage": "Procurement" },
    { "id": 3, "name": "Handle", "quantity": 1, "stage": "Procurement" }
  ]
}
```

---

### GET /bicycles

Lists all bicycles for the authenticated user.

**Response 200**

```json
[
  {
    "id": 1,
    "name": "Mountain Bike",
    "status": "In Progress",
    "created_at": "2026-06-28T10:00:00"
  }
]
```

---

### GET /bicycles/{id}

Returns bicycle details with parts.

**Response 200** — Same shape as POST /bicycles response.

**Response 404**

```json
{
  "detail": "Bicycle not found"
}
```

**Response 403**

```json
{
  "detail": "Access denied"
}
```

---

## Parts

### PUT /parts/{id}/quantity

Updates part quantity. Quantity must be greater than zero.

**Request**

```json
{
  "quantity": 5
}
```

**Response 200**

```json
{
  "success": true,
  "message": "Quantity updated successfully",
  "part": {
    "id": 1,
    "part_name": "Body",
    "quantity": 5,
    "stage": "Procurement"
  },
  "bicycle_status": "In Progress"
}
```

**Response 400**

```json
{
  "detail": "Quantity must be greater than zero"
}
```

---

### PUT /parts/{id}/next-stage

Progresses a part: Procurement → Assembly → Done.

**Response 200**

```json
{
  "success": true,
  "message": "Part moved to next stage successfully",
  "part": {
    "id": 1,
    "part_name": "Body",
    "quantity": 1,
    "stage": "Assembly"
  },
  "bicycle_status": "In Progress"
}
```

**Response 400**

```json
{
  "detail": "Part is already completed"
}
```

---

## Business Rules

| Rule | Description |
|------|-------------|
| Auto parts | Creating a bicycle auto-creates Body, Wheel, Handle |
| Part stages | Procurement → Assembly → Done |
| Bicycle status | Derived: all parts Done → bicycle Done; otherwise In Progress |
| Ownership | Users can only access their own bicycles and parts |
| Quantity | Must be ≥ 1 |

---

## Error Response Format

All errors return:

```json
{
  "detail": "<message>"
}
```

| Status | Common messages |
|--------|-----------------|
| 400 | Invalid quantity, invalid stage, part already completed |
| 401 | Invalid credentials, authentication required, invalid token |
| 403 | Access denied |
| 404 | Bicycle not found, part not found |
