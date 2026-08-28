# -*- coding: utf-8 -*-
import logging
import os, pytz
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from aiogram import Bot
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db import SessionLocal
from models import User
from reports import monthly_summary
from utils import now_local, ALLOWED_CHAT_IDS


logger = logging.getLogger(__name__)

TZ = os.getenv("TIMEZONE", "America/Bogota")
WEEKLY_DAY = int(os.getenv("WEEKLY_REPORT_DAY", "6"))
WEEKLY_HOUR = int(os.getenv("WEEKLY_REPORT_HOUR", "20"))


def format_cop(amount: float) -> str:
    """Formatea un monto como pesos colombianos"""
    return f"${amount:,.0f} COP".replace(",", ".")


def setup_scheduler(bot: Bot):
    sched = AsyncIOScheduler(timezone=TZ)

    async def weekly_job():
        # Solo se notifica a los chats autorizados: si alguien quedo registrado
        # en la base antes de activar la lista blanca, no debe seguir recibiendo
        # reportes.
        async with SessionLocal() as session:
            users = (await session.execute(select(User))).scalars().all()
            for u in users:
                if u.chat_id not in ALLOWED_CHAT_IDS:
                    continue
                try:
                    data = await monthly_summary(session, u.id, now_local())
                    msg = _format_summary_msg(data)
                    await bot.send_message(u.chat_id, msg, parse_mode="Markdown")
                except Exception as e:
                    # Un usuario que bloqueo el bot no debe impedir el envio
                    # al resto.
                    logger.warning("No se pudo enviar el reporte a %s: %s", u.chat_id, e)

    sched.add_job(weekly_job, CronTrigger(day_of_week=WEEKLY_DAY, hour=WEEKLY_HOUR, minute=0))
    sched.start()


def _format_summary_msg(d):
    """Formatea el mensaje de resumen semanal"""
    lines = ["📊 *Reporte semanal* (acumulado del mes)\n"]
    
    if d["budget"]:
        lines.append(f"💰 Presupuesto: `{format_cop(d['budget'])}`")
    
    lines.append(f"💸 Gastado: `{format_cop(d['spent'])}`")
    
    if d["remaining"] is not None:
        rem = d['remaining']
        emoji = "🟢" if rem >= 0 else "🔴"
        lines.append(f"{emoji} Restante: `{format_cop(rem)}`")
    
    if d["categories"]:
        lines.append("\n*📋 Por categoría:*")
        # Ordenar por monto descendente
        sorted_cats = sorted(d["categories"].items(), key=lambda x: -x[1])
        # Mostrar solo top 10 para no saturar
        for c, v in sorted_cats[:10]:
            lines.append(f"• {c}: `{format_cop(v)}`")
        if len(sorted_cats) > 10:
            lines.append(f"_...y {len(sorted_cats) - 10} categorías más_")
    
    return "\n".join(lines)