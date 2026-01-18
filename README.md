# Referral Management System - Backend Core

This repository contains the backend core for a scalable, financial-grade referral system.
It focuses on **financial correctness**, **accountability**, and **flexibility**.

##  Correctness & Design Philosophy

### 1. Immutable Ledger (The "Financial Truth")
We DO NOT store user balances in a mutable column (e.g., `User.balance += 50`).
Instead, we use an **append-only ledger** approach.

*   **How it works**: Every financial change is a new row in `ledger_entries`.
*   **Balance**: Derived by summing `amount` for a user.
*   **Reversals**: We never delete or update a past entry. We create a new entry with the negative amount.
*   **Why?**: This guarantees a perfect audit trail. If a bug happens, we can replay history.

### 2. Idempotency
We enforce idempotency using a unique `referral_id` constraint.
*   If the same webhook/event fires twice, the second attempt is caught at the database level.
*   This prevents double-spending/double-crediting.

### 3. Separation of Concerns
*   **Rewards Table**: Represents the *Business State* (Pending, Confirmed, Cancelled).
*   **Ledger Table**: Represents the *Financial Movement*.
*   Since a Reward might be "Confirmed" but not yet "Paid" (or paid then reversed), separating these allows the business logic to evolve without breaking financial integrity.

---

## Project Structure

```
/ledger_system
  /core         # DB Config
  /ledger       # Financial Models, Services, API
  /rules        # Rule Engine (AST & Logic)
main.py         # App Entrypoint
```

##  Setup & Run

1.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Run Server**
    ```bash
    python main.py
    ```
    API will be available at `http://localhost:8000/docs`.

### 3. Verify Implementation
We have included automated tests and demo scripts.

**Run Unit Tests (Ledger Logic)**
```bash
# Windows (PowerShell)
$env:PYTHONPATH='.'; pytest tests/test_ledger.py

# Linux/Mac
PYTHONPATH=. pytest tests/test_ledger.py
```

**Run Rule Engine Demo**
```bash
$env:PYTHONPATH='.'; python demo_rules.py
```

**Run LLM Parser Demo**
```bash
$env:PYTHONPATH='.'; python ledger_system/rules/llm_demo.py
```

##  Key Features Implemented

### Part 1: Financial Ledger
*   **`POST /api/v1/ledger/credit`**: Atomically creates a Reward + Ledger Entry.
*   **`POST /api/v1/ledger/reverse`**: Creates a reversal entry and updates status.
*   **`GET /api/v1/ledger/balance/{user_id}`**: Computes live balance.

### Part 2: Rule Engine
*   Located in `ledger_system/rules/`.
*   **`engine.py`**: Evaluates JSON-based rules against a context dict.
*   **`llm_demo.py`**: A script demonstrating how Natural Language prompts can be parsed into our Rule AST.
*   **`ui_mockup.html`**: A visual representation of a flow.

##  Tradeoffs & Future Improvements

1.  **Database**: Used SQLite for portability in this assessment. In prod, I would use PostgreSQL for concurrent transaction handling.
2.  **Concurrency**: The current `get_balance` does a sum every time. For scale, I would add a "snapshots" table that caches balances at midnight, and sums only recent entries.
3.  **Rule Engine**: Currently handles simple logic. In prod, I would support nested `ANY/ALL` groups and external API calls in actions.

---

