import io, pandas as pd
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from models import Expense, Budget
from utils import month_bounds
from datetime import date
import matplotlib
matplotlib.use("Agg")          # backend no interactivo
import matplotlib.pyplot as plt
import io


async def monthly_summary(session: AsyncSession, user_id: int, when) -> dict:
    start, end = month_bounds(when)
    q = select(Expense.category, func.sum(Expense.amount))\
    .where(Expense.user_id == user_id, Expense.date >= start, Expense.date < end)\
    .group_by(Expense.category)
    rows = (await session.execute(q)).all()
    spent_total = float(sum([r[1] or 0 for r in rows]))
    cat_breakdown = {r[0]: float(r[1] or 0) for r in rows}


    bq = select(Budget.amount).where(Budget.user_id==user_id, Budget.year==when.year, Budget.month==when.month)
    budget_row = (await session.execute(bq)).first()
    budget = float(budget_row[0]) if budget_row else 0.0


    remaining = budget - spent_total if budget else None
    return {
    "budget": budget,
    "spent": spent_total,
    "remaining": remaining,
    "categories": cat_breakdown,
    "start": start,
    "end": end
    }


async def export_month_csv(session: AsyncSession, user_id: int, when) -> bytes:
    start, end = month_bounds(when)
    q = select(Expense.date, Expense.category, Expense.amount, Expense.note)\
        .where(Expense.user_id==user_id, Expense.date>=start, Expense.date<end)\
        .order_by(Expense.date)
    rows = (await session.execute(q)).all()
    df = pd.DataFrame(rows, columns=["Fecha","Categoría","Monto","Nota"])
    buf = io.BytesIO()
    df.to_excel(buf, index=False, engine="openpyxl")
    buf.seek(0)
    return buf.read()

def chart_month_png(data: dict) -> bytes:
    cats = list(data.get("categories", {}).keys())
    vals = list(data.get("categories", {}).values())
    if not cats:
        return b""
    fig, ax = plt.subplots()
    if len(cats) <= 6:
        ax.pie(vals, labels=cats, autopct="%1.0f%%")
        ax.set_title("Gastos por categoría (mes)")
    else:
        ax.bar(cats, vals)
        ax.set_title("Gastos por categoría (mes)")
        ax.tick_params(axis='x', rotation=45)
    buf = io.BytesIO()
    plt.tight_layout()
    plt.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    return buf.read()