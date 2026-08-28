# -*- coding: utf-8 -*-
import os, asyncio, logging
from datetime import date
from decimal import Decimal
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, F, BaseMiddleware
from aiogram.types import Message, BufferedInputFile
from aiogram.filters import Command
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from db import SessionLocal, engine
from models import Base, User, Expense, Budget
from utils import now_local, parse_gasto_args, CATEGORIES, ALLOWED_CHAT_IDS
from reports import monthly_summary, export_month_csv
from scheduler import setup_scheduler

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

load_dotenv()
BOT_TOKEN = os.getenv("TELEGRAM_TOKEN")
assert BOT_TOKEN, "Falta TELEGRAM_TOKEN en .env"

bot = Bot(BOT_TOKEN)
dp = Dispatcher()


# --- Control de acceso -------------------------------------------------------
class AccessMiddleware(BaseMiddleware):
    """Descarta en silencio cualquier mensaje que no venga de un chat autorizado.

    Dos decisiones deliberadas:

    1. Falla cerrado. Si la lista de autorizados está vacía o mal formada, no
       entra nadie. Un bot que no responde es preferible a uno que queda
       abierto por un error de configuración.

    2. No responde nada al no autorizado. Un mensaje de rechazo, por genérico
       que sea, confirma que el bot existe, que está activo y que tiene control
       de acceso: es un oráculo que le ahorra trabajo de reconocimiento a quien
       sondea. En silencio, el bot es indistinguible de uno apagado o borrado.

    El evento sí queda registrado en el log local para poder auditar quién
    intentó entrar.
    """

    async def __call__(self, handler, event, data):
        user = getattr(event, "from_user", None)
        chat_id = getattr(user, "id", None)

        if chat_id not in ALLOWED_CHAT_IDS:
            logger.warning(
                "Acceso denegado | chat_id=%s username=%s",
                chat_id,
                getattr(user, "username", None),
            )
            return None  # sin respuesta: no confirmamos nada al remitente

        return await handler(event, data)


if not ALLOWED_CHAT_IDS:
    logger.warning(
        "ALLOWED_CHAT_IDS está vacío: el bot no atenderá a nadie. "
        "Agrega tu chat_id al archivo .env para habilitarte."
    )

# outer_middleware: se ejecuta ANTES de resolver filtros y handlers, de modo
# que un chat no autorizado nunca llega a tocar la logica del bot.
dp.message.outer_middleware(AccessMiddleware())


def format_cop(amount: float) -> str:
    """Formatea un monto como pesos colombianos"""
    return f"${amount:,.0f} COP".replace(",", ".")


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_or_create_user(chat_id: int, session: AsyncSession) -> User:
    """Obtiene o crea un usuario"""
    user = (await session.execute(
        select(User).where(User.chat_id == chat_id)
    )).scalar_one_or_none()
    
    if not user:
        user = User(chat_id=chat_id)
        session.add(user)
        await session.commit()
        await session.refresh(user)
    
    return user


@dp.message(Command("start"))
async def cmd_start(m: Message):
    try:
        async with SessionLocal() as session:
            await get_or_create_user(m.from_user.id, session)
        
        await m.answer(
            """👋 ¡Hola! Soy tu bot de *Gastos y Presupuesto*.

📝 *Comandos disponibles:*

💰 *Gestión de gastos:*
• /gasto <categoria> <monto> [nota] — Registrar gasto
• /undo — Deshacer último gasto
• /lista — Ver gastos del mes

📊 *Presupuesto y reportes:*
• /meta <monto> — Fijar presupuesto mensual
• /resumen — Ver avance del mes
• /reporte — Resumen por categorías
• /grafica — Gráfica visual de gastos

📁 *Exportar:*
• /csv — Descargar gastos en Excel

📋 *Información:*
• /categorias — Ver categorías y alias
• /ayuda — Ayuda detallada

_Ejemplo:_ `/gasto comida 25000 almuerzo`
""", 
            parse_mode="Markdown"
        )
    except Exception as e:
        logger.error(f"Error en /start: {e}")
        await m.answer("❌ Error al iniciar. Intenta de nuevo.")


@dp.message(Command("ayuda"))
async def cmd_ayuda(m: Message):
    await m.answer(
        """📖 *Guía de uso*

*1️⃣ Registrar un gasto:*
`/gasto <categoria> <monto> [nota]`
Ejemplo: `/gasto transporte 5000 taxi`
Ejemplo: `/gasto mercado 85000`

*2️⃣ Fijar presupuesto mensual:*
`/meta 600000`

*3️⃣ Ver alias de categorías:*
`/categorias`
Puedes usar "uber" en vez de "transporte"
Puedes usar "super" en vez de "supermercado"

*4️⃣ Consultar estado:*
• `/resumen` — Presupuesto vs gastado
• `/reporte` — Desglose por categoría
• `/lista` — Listado de gastos

*5️⃣ Exportar datos:*
• `/csv` — Descarga Excel con todos los gastos
• `/grafica` — Gráfica visual del mes

*6️⃣ Corregir errores:*
`/undo` — Elimina el último gasto registrado

💡 *Tip:* Puedes usar puntos o comas para decimales
Ejemplo: `12.50` o `12,50`
""",
        parse_mode="Markdown"
    )


@dp.message(Command("categorias"))
async def cmd_categorias(m: Message):
    """Muestra todas las categorías disponibles organizadas por tipo"""
    try:
        await m.answer(
            f"📋 *CATEGORÍAS DISPONIBLES* ({len(CATEGORIES)} opciones)\n\n"
            
            "🍔 *ALIMENTACIÓN*\n"
            "comida, supermercado, mercado, restaurante, cafeteria, panaderia, "
            "carniceria, fruteria, bebidas, licores, postres, snacks, domicilio\n\n"
            
            "🚗 *TRANSPORTE*\n"
            "transporte, uber, taxi, bus, metro, combustible, parqueadero, peajes, "
            "mantenimiento vehiculo, lavado auto, mecanico, soat, seguro vehiculo\n\n"
            
            "🏠 *VIVIENDA*\n"
            "arriendo, vivienda, hipoteca, hogar, muebles, decoracion, electrodomesticos, "
            "ferreteria, jardineria, limpieza hogar, reparaciones\n\n"
            
            "⚡ *SERVICIOS*\n"
            "servicios, energia, agua, gas, internet, telefono, tv cable\n\n"
            
            "🏥 *SALUD*\n"
            "salud, medico, hospital, farmacia, laboratorio, odontologia, "
            "oftalmologia, psicologia, terapia, spa, nutricionista\n\n"
            
            "📚 *EDUCACIÓN*\n"
            "educacion, colegio, universidad, curso, libros, papeleria, "
            "educacion online, idiomas\n\n"
            
            "💻 *TECNOLOGÍA*\n"
            "tecnologia, laptop, pc, tablet, celular compra, software, "
            "videojuegos, consola, apps\n\n"
            
            "🎬 *ENTRETENIMIENTO*\n"
            "ocio, entretenimiento, cine, teatro, concierto, museo, eventos, "
            "bar, discoteca\n\n"
            
            "📺 *SUSCRIPCIONES*\n"
            "suscripciones, netflix, spotify, amazon prime, hbo, disney, "
            "youtube premium\n\n"
            
            "💪 *DEPORTE*\n"
            "deporte, gym, fitness, yoga, crossfit, natacion, futbol, "
            "suplementos\n\n"
            
            "💄 *BELLEZA*\n"
            "belleza, peluqueria, salon, barberia, uñas, facial, depilacion, "
            "maquillaje, perfume\n\n"
            
            "👕 *ROPA*\n"
            "ropa, zapatos, accesorios, bolsos, joyas, relojes, gafas\n\n"
            
            "🐕 *MASCOTAS*\n"
            "mascotas, veterinario, comida mascotas, grooming\n\n"
            
            "💳 *FINANZAS*\n"
            "banco, comisiones, impuestos, seguros, prestamo, credito, "
            "tarjeta credito\n\n"
            
            "🎁 *REGALOS Y SOCIAL*\n"
            "regalos, flores, cumpleaños, navidad, boda\n\n"
            
            "✈️ *VIAJES*\n"
            "viajes, avion, hotel, tours, visa, pasaporte\n\n"
            
            "💰 *INVERSIONES*\n"
            "inversiones, acciones, crypto, ahorro\n\n"
            
            "🆘 *EMERGENCIAS*\n"
            "emergencia, urgencia, imprevisto\n\n"
            
            "🔄 *ALIAS MÁS USADOS:*\n"
            "uber, super, netflix, gym, medico, cafe, renta, luz, "
            "celular, rappi, vuelo, hotel\n\n"
            
            "💡 *Ejemplos:*\n"
            "`/gasto uber 25000`\n"
            "`/gasto super 85000 mercado semanal`\n"
            "`/gasto netflix 45000`\n"
            "`/gasto gym 120000 mensualidad`",
            parse_mode="Markdown"
        )
    except Exception as e:
        logger.error(f"Error en /categorias: {e}")
        await m.answer(
            "📋 Categorías disponibles:\n\n"
            "Principales: comida, transporte, salud, vivienda, servicios, "
            "educacion, tecnologia, entretenimiento, deporte, ropa, mascotas\n\n"
            "Usa /ayuda para más información"
        )


@dp.message(Command("gasto"))
async def cmd_gasto(m: Message):
    try:
        cat, amount, note = parse_gasto_args(m.text)
    except ValueError as e:
        return await m.answer(f"❌ {str(e)}")
    
    try:
        dt = now_local().date()
        async with SessionLocal() as session:
            user = await get_or_create_user(m.from_user.id, session)
            ex = Expense(user_id=user.id, date=dt, category=cat, amount=amount, note=note)
            session.add(ex)
            await session.commit()
        
        msg = f"✅ *Gasto registrado*\n\n"
        msg += f"📂 Categoría: `{cat}`\n"
        msg += f"💵 Monto: *{format_cop(amount)}*\n"
        if note:
            msg += f"📝 Nota: _{note}_\n"
        msg += f"\n💡 Usa /undo para deshacer"
        
        await m.answer(msg, parse_mode="Markdown")
        
    except Exception as e:
        logger.error(f"Error en /gasto: {e}")
        await m.answer("❌ Error al guardar el gasto. Intenta de nuevo.")


@dp.message(Command("meta"))
async def cmd_meta(m: Message):
    parts = m.text.split()
    if len(parts) < 2:
        return await m.answer("❌ Uso: `/meta <monto>`\nEjemplo: `/meta 600000`", parse_mode="Markdown")
    
    try:
        amt = float(Decimal(parts[1].replace(",", ".")))
        if amt <= 0:
            raise ValueError
    except Exception:
        return await m.answer("❌ Monto inválido. Ej: `/meta 600000`", parse_mode="Markdown")
    
    try:
        now = now_local()
        async with SessionLocal() as session:
            user = await get_or_create_user(m.from_user.id, session)
            
            # Buscar presupuesto existente del mes
            existing = (await session.execute(
                select(Budget).where(
                    Budget.user_id == user.id,
                    Budget.year == now.year,
                    Budget.month == now.month
                )
            )).scalar_one_or_none()
            
            if existing:
                existing.amount = amt
                action = "actualizado"
            else:
                budget = Budget(
                    user_id=user.id,
                    year=now.year,
                    month=now.month,
                    amount=amt
                )
                session.add(budget)
                action = "establecido"
            
            await session.commit()
        
        await m.answer(
            f"✅ *Presupuesto {action}*\n\n"
            f"💰 Monto: `{format_cop(amt)}`\n"
            f"📅 Mes: {now.strftime('%B %Y')}\n\n"
            f"Usa /resumen para ver tu avance",
            parse_mode="Markdown"
        )
        
    except Exception as e:
        logger.error(f"Error en /meta: {e}")
        await m.answer("❌ Error al guardar el presupuesto. Intenta de nuevo.")


@dp.message(Command("resumen"))
async def cmd_resumen(m: Message):
    try:
        async with SessionLocal() as session:
            user = await get_or_create_user(m.from_user.id, session)
            data = await monthly_summary(session, user.id, now_local())
        
        lines = ["📊 *Resumen del mes*\n"]
        
        if data["budget"]:
            lines.append(f"💰 Presupuesto: `{format_cop(data['budget'])}`")
            lines.append(f"💸 Gastado: `{format_cop(data['spent'])}`")
            
            if data["remaining"] is not None:
                rem = data['remaining']
                percent = (data['spent'] / data['budget'] * 100) if data['budget'] > 0 else 0
                
                if rem >= 0:
                    emoji = "🟢" if percent < 80 else "🟡"
                else:
                    emoji = "🔴"
                
                lines.append(f"{emoji} Restante: `{format_cop(rem)}`")
                lines.append(f"📈 Uso: `{percent:.1f}%`")
        else:
            lines.append(f"💸 Gastado: `{format_cop(data['spent'])}`")
            lines.append(f"\n💡 Define tu presupuesto con /meta")
        
        await m.answer("\n".join(lines), parse_mode="Markdown")
        
    except Exception as e:
        logger.error(f"Error en /resumen: {e}")
        await m.answer("❌ Error al generar resumen.")


@dp.message(Command("reporte"))
async def cmd_reporte(m: Message):
    try:
        async with SessionLocal() as session:
            user = await get_or_create_user(m.from_user.id, session)
            data = await monthly_summary(session, user.id, now_local())
        
        if not data["categories"]:
            return await m.answer("📭 Aún no hay gastos este mes.\n\nUsa `/gasto` para registrar.", parse_mode="Markdown")
        
        lines = ["📈 *Gastos por categoría*\n"]
        total = data["spent"]
        
        for c, v in sorted(data["categories"].items(), key=lambda x: -x[1]):
            percent = (v / total * 100) if total > 0 else 0
            lines.append(f"• *{c}*: `{format_cop(v)}` ({percent:.1f}%)")
        
        lines.append(f"\n💰 *Total:* `{format_cop(total)}`")
        
        await m.answer("\n".join(lines), parse_mode="Markdown")
        
    except Exception as e:
        logger.error(f"Error en /reporte: {e}")
        await m.answer("❌ Error al generar reporte.")


@dp.message(Command("lista"))
async def cmd_lista(m: Message):
    """Muestra listado de gastos del mes"""
    try:
        async with SessionLocal() as session:
            user = await get_or_create_user(m.from_user.id, session)
            now = now_local()
            from utils import month_bounds
            start, end = month_bounds(now)
            
            q = select(Expense)\
                .where(Expense.user_id == user.id, Expense.date >= start, Expense.date < end)\
                .order_by(Expense.date.desc())\
                .limit(20)
            
            expenses = (await session.execute(q)).scalars().all()
            
            if not expenses:
                return await m.answer("📭 No hay gastos registrados este mes.")
            
            lines = [f"📋 *Últimos gastos ({len(expenses)})*\n"]
            
            for exp in expenses:
                date_str = exp.date.strftime("%d/%m")
                note_str = f" — _{exp.note}_" if exp.note else ""
                lines.append(f"• {date_str} | {exp.category}: `{format_cop(float(exp.amount))}`{note_str}")
            
            if len(expenses) == 20:
                lines.append("\n_Mostrando últimos 20 gastos_")
            
            await m.answer("\n".join(lines), parse_mode="Markdown")
            
    except Exception as e:
        logger.error(f"Error en /lista: {e}")
        await m.answer("❌ Error al listar gastos.")


@dp.message(Command("csv"))
async def cmd_csv(m: Message):
    try:
        async with SessionLocal() as session:
            user = await get_or_create_user(m.from_user.id, session)
            content = await export_month_csv(session, user.id, now_local())
        
        if len(content) < 100:  # Archivo muy pequeño = sin datos
            return await m.answer("📭 No hay gastos para exportar este mes.")
        
        now = now_local()
        filename = f"gastos_{now.strftime('%Y_%m')}.xlsx"
        await m.answer_document(
            BufferedInputFile(content, filename=filename),
            caption="📊 Aquí está tu reporte en Excel"
        )
        
    except Exception as e:
        logger.error(f"Error en /csv: {e}")
        await m.answer("❌ Error al generar archivo Excel.")


@dp.message(Command("grafica"))
async def cmd_grafica(m: Message):
    try:
        async with SessionLocal() as session:
            user = await get_or_create_user(m.from_user.id, session)
            data = await monthly_summary(session, user.id, now_local())
        
        if not data["categories"]:
            return await m.answer("📭 Aún no hay datos para graficar este mes.")
        
        from reports import chart_month_png
        png = chart_month_png(data)
        
        if not png:
            return await m.answer("❌ Error al generar gráfica.")
        
        await m.answer_photo(
            BufferedInputFile(png, filename="grafica_mes.png"),
            caption=f"📊 Gastos del mes: {format_cop(data['spent'])}"
        )
        
    except Exception as e:
        logger.error(f"Error en /grafica: {e}")
        await m.answer("❌ Error al generar gráfica.")


@dp.message(Command("undo"))
async def cmd_undo(m: Message):
    try:
        async with SessionLocal() as session:
            user = await get_or_create_user(m.from_user.id, session)
            
            last = (await session.execute(
                select(Expense)
                .where(Expense.user_id == user.id)
                .order_by(Expense.id.desc())
                .limit(1)
            )).scalar_one_or_none()
            
            if not last:
                return await m.answer("📭 No hay gastos para deshacer.")
            
            cat, amt, note = last.category, float(last.amount), last.note
            await session.delete(last)
            await session.commit()
        
        msg = f"↩️ *Gasto eliminado*\n\n"
        msg += f"📂 {cat}: `{format_cop(amt)}`"
        if note:
            msg += f"\n📝 _{note}_"
        
        await m.answer(msg, parse_mode="Markdown")
        
    except Exception as e:
        logger.error(f"Error en /undo: {e}")
        await m.answer("❌ Error al deshacer gasto.")


@dp.message()
async def handle_unknown(m: Message):
    """Maneja mensajes no reconocidos"""
    await m.answer(
        "❓ No entendí ese comando.\n\n"
        "Usa /ayuda para ver los comandos disponibles."
    )


async def main():
    try:
        logger.info("Iniciando bot...")
        await init_db()
        logger.info("Base de datos inicializada")
        
        setup_scheduler(bot)
        logger.info("Scheduler configurado")
        
        logger.info("Bot iniciado correctamente ✅")
        await dp.start_polling(bot)
        
    except Exception as e:
        logger.error(f"Error fatal: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())