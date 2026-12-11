
import sqlite3
import os
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(title="Wiremit Money Transfer Service")

DATABASE = Path(os.getenv(
    "DATABASE_PATH",
    str(Path(__file__).resolve().parent.parent / "wiremit.db")
))
SCHEMA = Path(__file__).resolve().parent.parent / "schema.sql"

VALID_STATUSES = ("PENDING", "PAID", "FAILED", "CANCELLED")


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    if not SCHEMA.exists():
        raise RuntimeError("schema.sql was not found")
    conn = get_db()
    try:
        conn.executescript(SCHEMA.read_text(encoding="utf-8"))
        conn.commit()
    finally:
        conn.close()


@app.on_event("startup")
def startup():
    initialize_database()
initialize_database()

def calculate_fee(amount):
    amount = Decimal(str(amount))
    fee = max(amount * Decimal("0.03"), Decimal("2.00"))
    return fee.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class TransferRequest(BaseModel):
    customerId: int = Field(gt=0)
    recipientId: int = Field(gt=0)
    amount: Decimal = Field(ge=Decimal("10"), le=Decimal("1000"))


@app.get("/")
def home():
    return {"message": "Wiremit Money Transfer Service"}


@app.get("/health")
def health_check():
    try:
        conn = get_db()
        conn.execute("SELECT 1")
        conn.close()
        return {"status": "ok"}
    except sqlite3.Error:
        raise HTTPException(status_code=503, detail="Database unavailable")


@app.post("/transfers", status_code=201)
def create_transfer(transfer: TransferRequest):
    amount = transfer.amount.quantize(Decimal("0.01"))
    fee = calculate_fee(amount)
    total = amount + fee

    conn = get_db()
    try:
        customer = conn.execute(
            "SELECT id FROM customers WHERE id = ?",
            (transfer.customerId,)
        ).fetchone()

        if customer is None:
            raise HTTPException(status_code=400, detail="Customer does not exist")

        recipient = conn.execute(
            "SELECT id FROM recipients WHERE id = ? AND customer_id = ?",
            (transfer.recipientId, transfer.customerId)
        ).fetchone()

        if recipient is None:
            raise HTTPException(
                status_code=400,
                detail="Recipient does not belong to this customer"
            )

        cursor = conn.execute("""
            INSERT INTO transfers
            (customer_id, recipient_id, amount, fee, total, status, created_at)
            VALUES (?, ?, ?, ?, ?, 'PENDING', ?)
        """, (
            transfer.customerId,
            transfer.recipientId,
            str(amount),
            str(fee),
            str(total),
            datetime.now(timezone.utc).isoformat()
        ))
        conn.commit()

        return {
            "id": cursor.lastrowid,
            "customerId": transfer.customerId,
            "recipientId": transfer.recipientId,
            "amount": str(amount),
            "fee": str(fee),
            "total": str(total),
            "status": "PENDING"
        }
    finally:
        conn.close()


@app.get("/transfers/{transfer_id}")
def get_transfer(transfer_id: int):
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT * FROM transfers WHERE id = ?",
            (transfer_id,)
        ).fetchone()

        if row is None:
            raise HTTPException(status_code=404, detail="Transfer not found")

        return dict(row)
    finally:
        conn.close()


@app.patch("/transfers/{transfer_id}/cancel")
def cancel_transfer(transfer_id: int):
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT status FROM transfers WHERE id = ?",
            (transfer_id,)
        ).fetchone()

        if row is None:
            raise HTTPException(status_code=404, detail="Transfer not found")

        if row["status"] != "PENDING":
            raise HTTPException(
                status_code=409,
                detail="Only PENDING transfers can be cancelled"
            )

        conn.execute(
            "UPDATE transfers SET status = 'CANCELLED' WHERE id = ?",
            (transfer_id,)
        )
        conn.commit()
        return {"id": transfer_id, "status": "CANCELLED"}
    finally:
        conn.close()


@app.get("/customers/{customer_id}/transfers")
def get_customer_transfers(
    customer_id: int,
    status: str | None = Query(default=None)
):
    conn = get_db()
    try:
        customer = conn.execute(
            "SELECT id FROM customers WHERE id = ?",
            (customer_id,)
        ).fetchone()

        if customer is None:
            raise HTTPException(status_code=404, detail="Customer not found")

        if status is not None:
            status = status.upper()
            if status not in VALID_STATUSES:
                raise HTTPException(status_code=400, detail="Invalid transfer status")

            rows = conn.execute("""
                SELECT * FROM transfers
                WHERE customer_id = ? AND status = ?
                ORDER BY created_at DESC
            """, (customer_id, status)).fetchall()
        else:
            rows = conn.execute("""
                SELECT * FROM transfers
                WHERE customer_id = ?
                ORDER BY created_at DESC
            """, (customer_id,)).fetchall()

        return [dict(row) for row in rows]
    finally:
        conn.close()
