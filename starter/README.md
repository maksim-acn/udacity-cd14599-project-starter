# Udatracker Starter Code

This directory contains the completed Udatracker project. The backend implements
the order tracking logic and Flask API used by the provided frontend.

## Reflection

- I kept validation inside `OrderTracker` so the Flask routes can stay thin and
  focus on request/response formatting. Copying order dictionaries before status
  updates avoids accidental in-place mutation of storage data.
- The unit tests drove the smallest useful behavior for each method: creating
  orders, rejecting bad input, fetching by ID, updating status, and filtering by
  status. The API tests then confirmed that the HTTP layer calls that logic
  correctly.
- A natural next improvement would be persistent storage so orders survive a
  server restart. After that, a DELETE endpoint would round out the CRUD surface.

```
.
├── backend
│   ├── __init__.py
│   ├── app.py
│   ├── in_memory_storage.py
│   ├── order_tracker.py
│   ├── requirements.txt
│   └── tests
│       ├── __init__.py
│       ├── test_api.py
│       └── test_order_tracker.py
├── frontend
│   ├── css
│   │   └── style.css
│   ├── index.html
│   └── js
│       └── script.js
├── pytest.ini
└── README.md
```
