import sqlite3
from datetime import datetime

DB_NAME = "payments.db"


def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                status TEXT CHECK(status IN ('paid', 'pending')) NOT NULL DEFAULT 'pending',
                due_date TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


def add_payment():
    title = input("Description (e.g., Electricity Bill, Client Invoice): ").strip()
    try:
        amount = float(input("Amount: ").strip())
    except ValueError:
        print("Invalid amount. Please enter a number.")
        return

    category = input("Category (e.g., Utilities, Rent, Freelance): ").strip() or "General"
    status = input("Status (paid/pending) [pending]: ").strip().lower() or "pending"
    if status not in ("paid", "pending"):
        print("Invalid status. Defaulting to 'pending'.")
        status = "pending"

    due_date = input("Due date (YYYY-MM-DD) [today]: ").strip() or datetime.now().strftime("%Y-%m-%d")
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            "INSERT INTO payments (title, amount, category, status, due_date, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (title, amount, category, status, due_date, created_at),
        )
    print("Payment added successfully.")


def list_payments(status_filter=None):
    query = "SELECT id, title, amount, category, status, due_date FROM payments"
    params = ()
    if status_filter:
        query += " WHERE status = ?"
        params = (status_filter,)
    query += " ORDER BY due_date ASC"

    with sqlite3.connect(DB_NAME) as conn:
        rows = conn.execute(query, params).fetchall()

    if not rows:
        print("\nNo payments found.")
        return

    print(f"\n{'ID':<4} {'Title':<25} {'Amount':>10} {'Category':<15} {'Status':<10} {'Due Date':<12}")
    print("-" * 80)
    for r in rows:
        print(f"{r[0]:<4} {r[1][:24]:<25} {r[2]:>10.2f} {r[3][:14]:<15} {r[4]:<10} {r[5]:<12}")


def mark_as_paid():
    try:
        payment_id = int(input("Enter Payment ID to mark as paid: ").strip())
    except ValueError:
        print("Invalid ID.")
        return

    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.execute("UPDATE payments SET status = 'paid' WHERE id = ?", (payment_id,))
        if cursor.rowcount:
            print(f"Payment #{payment_id} marked as paid.")
        else:
            print(f"Payment #{payment_id} not found.")


def delete_payment():
    try:
        payment_id = int(input("Enter Payment ID to delete: ").strip())
    except ValueError:
        print("Invalid ID.")
        return

    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.execute("DELETE FROM payments WHERE id = ?", (payment_id,))
        if cursor.rowcount:
            print(f"Payment #{payment_id} deleted.")
        else:
            print(f"Payment #{payment_id} not found.")


def show_summary():
    with sqlite3.connect(DB_NAME) as conn:
        paid = conn.execute("SELECT COALESCE(SUM(amount), 0) FROM payments WHERE status = 'paid'").fetchone()[0]
        pending = conn.execute("SELECT COALESCE(SUM(amount), 0) FROM payments WHERE status = 'pending'").fetchone()[0]

    print("\n--- Payment Summary ---")
    print(f"Total Paid:    {paid:,.2f}")
    print(f"Total Pending: {pending:,.2f}")
    print(f"Overall Total: {paid + pending:,.2f}")


def main():
    init_db()
    menu = """
=== Payment Tracker ===
1. Add Payment
2. View All Payments
3. View Pending Payments
4. Mark Payment as Paid
5. Delete Payment
6. View Summary
7. Exit
"""
    while True:
        print(menu)
        choice = input("Choose an option (1-7): ").strip()
        if choice == "1":
            add_payment()
        elif choice == "2":
            list_payments()
        elif choice == "3":
            list_payments(status_filter="pending")
        elif choice == "4":
            mark_as_paid()
        elif choice == "5":
            delete_payment()
        elif choice == "6":
            show_summary()
        elif choice == "7":
            print("Goodbye.")
            break
        else:
            print("Invalid choice. Select a number from 1 to 7.")


if __name__ == "__main__":
    main()
    
