# Udatracker Implementation Plan

## Summary

Complete the prescribed Udacity scope for the Order Tracking TDD project:
implement backend order logic, add learner-authored unit tests, implement the
Flask API used by the provided frontend, verify with pytest, and add the
required README reflection.

## Implementation Changes

- Run all verification commands from `starter/`.
- Implement `OrderTracker` in `starter/backend/order_tracker.py` with the order
  shape `order_id`, `item_name`, `quantity`, `customer_id`, and `status`.
- Use allowed statuses: `pending`, `processing`, `shipped`, `delivered`, and
  `cancelled`.
- Validate required text fields, positive integer quantities, duplicate order
  IDs, and valid statuses before saving.
- Return order dictionaries from create, retrieve, update, list, and filter
  operations.

## API Contract

- Implement the existing Flask routes in `starter/backend/app.py` while keeping
  business rules in `OrderTracker`.
- `POST /api/orders` returns created order JSON with `201`; validation errors
  return `400`, and duplicate IDs return `409`.
- `GET /api/orders/<order_id>` returns order JSON with `200` or `404` when not
  found.
- `PUT /api/orders/<order_id>/status` returns updated order JSON with `200`;
  invalid input returns `400`, and missing orders return `404`.
- `GET /api/orders` returns all orders with `200`; `?status=<status>` filters or
  returns `400` for invalid status.
- Error responses use the shape `{ "error": "message" }`.

## Tests

- Add learner-authored unit tests in
  `starter/backend/tests/test_order_tracker.py`.
- Cover successful add, duplicate IDs, invalid quantity, missing fields,
  explicit valid status, invalid status, get existing/missing/empty ID, update
  success/invalid status/missing order/empty ID, list all empty/multiple, and
  filter matching/none/invalid status.
- Preserve the provided integration tests in `starter/backend/tests/test_api.py`.
- Verify with:
  - `python3 -m pytest backend/tests/test_order_tracker.py`
  - `python3 -m pytest backend/tests/test_api.py`
  - `python3 -m pytest`

## README And Manual Check

- Add a short reflection to `starter/README.md` covering a design decision, a
  testing insight, and a next-step improvement.
- After tests pass, optionally run `python3 -m backend.app` from `starter/` and
  verify the frontend at `http://127.0.0.1:5000`.

## Assumptions

- Keep Delete, customer filtering, Docker, and OpenAPI docs out of scope.
- Preserve in-memory storage and existing frontend files.
- Treat the course API endpoints and provided integration tests as the ground
  truth for behavior.
