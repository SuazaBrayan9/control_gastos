# 🚀 GUÍA DE INICIO RÁPIDO

## ⚡ Comenzar en 3 minutos

### Paso 1: Obtén tu Token de Telegram (2 min)
1. Abre Telegram y busca: **@BotFather**
2. Envía: `/newbot`
3. Elige un nombre: "Mi Bot de Gastos"
4. Elige un username: "misGastosBot" (debe terminar en "bot")
5. **Copia el token** que te da (algo como: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### Paso 2: Configura el Bot (30 seg)
```bash
# Copia el archivo de ejemplo
cp .env.example .env

# Edita y pega tu token
nano .env  # o usa tu editor favorito
# Cambia: TELEGRAM_TOKEN=tu_token_aqui
# Por: TELEGRAM_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
```

### Paso 2b: Autorízate a ti mismo (20 seg)

El bot es **privado**: solo responde a los chats que estén en la lista blanca.
Si te saltas este paso, el bot arranca pero no te contestará.

```bash
# 1. Escríbele a @userinfobot en Telegram: te responde con tu chat_id
# 2. Agrégalo al .env
#    ALLOWED_CHAT_IDS=123456789
#
# ¿Varias personas? Sepáralas por coma:
#    ALLOWED_CHAT_IDS=123456789,987654321
```

### Paso 3: Inicia el Bot (30 seg)

**Opción A - Con Docker (Recomendado):**
```bash
docker-compose up -d
# Listo! 🎉
```

**Opción B - Local con Python:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
# Listo! 🎉
```

### Paso 4: Prueba tu Bot
1. Busca tu bot en Telegram por el username que elegiste
2. Envía: `/start`
3. ¡Ya está funcionando! 🎊

---

## 📱 Primeros Comandos

### Registra tu primer gasto:
```
/gasto comida 25000 almuerzo
```

### Define tu presupuesto mensual:
```
/meta 800000
```

### Ve cómo vas:
```
/resumen
```

### Obtén un reporte detallado:
```
/reporte
```

---

## 🎯 Uso Diario Típico

**Por la mañana:**
```
/gasto cafe 5000 desayuno
/gasto transporte 3500 metro
```

**Al mediodía:**
```
/gasto comida 18000 almuerzo
```

**Por la tarde:**
```
/gasto uber 25000 reunión cliente
```

**Antes de dormir:**
```
/resumen  # Ver cómo voy en el mes
```

**Fin de mes:**
```
/csv  # Descargar todo en Excel
```

---

## 🔧 Comandos Útiles del Script

Si usas el script `bot_utils.sh`:

```bash
# Ver si el bot está corriendo
./bot_utils.sh status

# Ver logs en tiempo real
./bot_utils.sh logs

# Crear backup de tu base de datos
./bot_utils.sh backup

# Ver estadísticas
./bot_utils.sh stats

# Reiniciar el bot
./bot_utils.sh restart
```

---

## 🐛 Solución Rápida de Problemas

### "El bot no responde"
```bash
# Verifica que el bot esté corriendo
docker-compose ps

# Ve los logs para ver errores
docker-compose logs bot

# Reinicia
docker-compose restart
```

### "Token inválido"
1. Verifica que copiaste bien el token completo
2. No debe tener espacios al inicio/final
3. Revisa en .env que esté bien escrito

### "No se guarda el presupuesto"
✅ **Ya está corregido!** Asegúrate de usar `app.py` de este proyecto

---

## 💡 Tips Pro

### 1. Usa Alias
En vez de escribir "supermercado", puedes escribir "super":
```
/gasto super 85000
```

### 2. Agrega Notas
Las notas te ayudan a recordar:
```
/gasto comida 45000 cena con María
```

### 3. Te Equivocaste?
```
/undo  # Deshace el último gasto
```

### 4. Ve tus gastos recientes
```
/lista  # Últimos 20 gastos
```

### 5. Exporta para análisis
```
/csv  # Descarga Excel
# Abre en Excel/Google Sheets y analiza
```

---

## 📊 Ejemplo de Flujo Mensual

**Día 1 del mes:**
```
/meta 1000000  # Define presupuesto
```

**Durante el mes:**
```
/gasto [categoría] [monto] [nota]  # Cada que gastas
```

**Cada semana:**
```
/resumen  # Verificar que vas bien
```

**Día 15:**
```
/reporte  # Ver en qué gastas más
/grafica  # Ver visual
```

**Fin de mes:**
```
/csv  # Exportar todo
/resumen  # Balance final
```

---

## 🎓 Categorías Más Usadas

### Para compras diarias:
- `comida`, `super`, `mercado`
- `transporte`, `uber`, `metro`

### Para pagos mensuales:
- `arriendo`, `servicios`
- `internet`, `telefono`
- `luz`, `agua`, `gas`

### Para entretenimiento:
- `netflix`, `spotify` (→ suscripciones)
- `cine` (→ entretenimiento)
- `gym` (→ deporte)

### Para emergencias:
- `medico`, `farmacia` (→ salud)

---

## 🔒 Seguridad

✅ **Tu información está segura:**
- La base de datos está en TU servidor
- No enviamos datos a terceros
- El bot solo habla contigo

⚠️ **Importante:**
- NO compartas tu token de Telegram
- NO subas tu archivo `.env` a GitHub
- Haz backups regulares: `./bot_utils.sh backup`

---

## 🆘 Necesitas Ayuda?

1. **Dentro del bot**: Envía `/ayuda`
2. **Documentación completa**: Lee `README.md`
3. **Problemas técnicos**: Revisa `MEJORAS.md`
4. **Ver logs**: `./bot_utils.sh logs`

---

## 🎉 ¡Listo para Empezar!

Tu bot ya está configurado y listo para usar. 

**Siguiente paso:** Abre Telegram, busca tu bot, y envía `/start`

**¿Dudas?** Revisa `/ayuda` dentro del bot

**¡A controlar esos gastos! 💪💰**

---

_Creado con ❤️ para ayudarte a administrar mejor tu dinero_