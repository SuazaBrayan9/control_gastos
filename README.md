# 🤖 Bot de Telegram - Control de Gastos Personales

Bot inteligente para gestionar gastos personales, presupuestos mensuales y generar reportes detallados directamente desde Telegram.

## ✨ Características

- 💰 **Registro de gastos** con categorías y notas
- 📊 **Presupuestos mensuales** con alertas
- 📈 **Reportes detallados** por categoría
- 📉 **Gráficas visuales** de gastos
- 📁 **Exportación a Excel** (.xlsx)
- 🔄 **Alias inteligentes** para categorías
- 📅 **Reportes semanales automáticos**
- ↩️ **Deshacer gastos** con un comando
- 🌍 **Soporte de zona horaria**

## 🚀 Instalación Rápida

### Opción 1: Docker (Recomendado)

```bash
# 1. Clonar repositorio
git clone https://github.com/SuazaBrayan9/control_gastos.git
cd control_gastos

# 2. Configurar variables
cp .env.example .env
nano .env  # Agregar tu TELEGRAM_TOKEN

# 3. Ejecutar
docker-compose up -d

# Ver logs
docker-compose logs -f
```

### Opción 2: Local (Python)

```bash
# 1. Crear entorno virtual
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Configurar .env
cp .env.example .env
nano .env  # Agregar tu TELEGRAM_TOKEN

# 4. Ejecutar
python app.py
```

## 🔑 Configuración

### Obtener Token de Telegram

1. Habla con [@BotFather](https://t.me/BotFather)
2. Envía `/newbot`
3. Sigue las instrucciones
4. Copia el token y agrégalo a `.env`

### Variables de Entorno

Copia la plantilla y completa los valores:

```bash
cp .env.example .env
```

| Variable | Obligatoria | Descripción |
|---|---|---|
| `TELEGRAM_TOKEN` | Sí | Token entregado por [@BotFather](https://t.me/BotFather) |
| `ALLOWED_CHAT_IDS` | Sí | Chats autorizados, separados por coma. Sin esto el bot no responde a nadie |
| `DATABASE_URL` | No | Por defecto SQLite en `./data/gastos.db` |
| `TIMEZONE` | No | Zona horaria IANA. Por defecto `America/Bogota` |
| `WEEKLY_REPORT_DAY` | No | 0 = lunes … 6 = domingo. Por defecto `6` |
| `WEEKLY_REPORT_HOUR` | No | Hora en formato 24 h. Por defecto `20` |
| `LOG_LEVEL` | No | `DEBUG`, `INFO`, `WARNING` o `ERROR` |

Para conocer tu `chat_id`, escríbele a [@userinfobot](https://t.me/userinfobot).

## 📖 Uso

### Comandos Principales

| Comando | Descripción | Ejemplo |
|---------|-------------|---------|
| `/start` | Iniciar bot | `/start` |
| `/gasto` | Registrar gasto | `/gasto comida 25000 almuerzo` |
| `/meta` | Definir presupuesto | `/meta 600000` |
| `/resumen` | Ver estado del mes | `/resumen` |
| `/reporte` | Desglose por categoría | `/reporte` |
| `/lista` | Ver últimos gastos | `/lista` |
| `/csv` | Descargar Excel | `/csv` |
| `/grafica` | Ver gráfica visual | `/grafica` |
| `/undo` | Deshacer último gasto | `/undo` |
| `/categorias` | Ver categorías | `/categorias` |

### Ejemplos de Uso

```bash
# Registrar un gasto simple
/gasto transporte 5000

# Gasto con nota descriptiva
/gasto comida 35000 almuerzo con equipo

# Usar alias (uber = transporte)
/gasto uber 18500 reunión cliente

# Fijar presupuesto mensual
/meta 800000

# Ver cuánto has gastado
/resumen

# Deshacer si te equivocaste
/undo
```

## 📂 Estructura del Proyecto

```
├── app.py              # Archivo principal del bot
├── db.py               # Configuración de base de datos
├── models.py           # Modelos SQLAlchemy
├── utils.py            # Funciones auxiliares
├── reports.py          # Generación de reportes
├── scheduler.py        # Tareas programadas
├── requirements.txt    # Dependencias Python
├── Dockerfile          # Imagen Docker
├── docker-compose.yml  # Orquestación
└── .env.example        # Variables de ejemplo
```

## 🎨 Categorías Disponibles

### Categorías Principales
- `transporte`, `comida`, `salud`, `hogar`, `servicios`
- `educacion`, `ocio`, `ropa`, `tecnologia`, `otros`
- `vivienda`, `arriendo`, `mercado`, `supermercado`

### Alias Inteligentes
- `uber` → `transporte`
- `super` → `supermercado`
- `netflix` → `suscripciones`
- `gym` → `deporte`
- `medico` → `salud`
- ¡Y muchos más!

## 🔧 Desarrollo

### Agregar Nueva Categoría

```python
# En utils.py
CATEGORIES = [
    # ... categorías existentes
    "nueva_categoria"
]

ALIASES = {
    # ... aliases existentes
    "alias": "nueva_categoria"
}
```

### Ejecutar Tests

```bash
# (Agregar tests aquí cuando estén disponibles)
pytest tests/
```

## 📊 Base de Datos

### SQLite (Por Defecto)
- Perfecto para uso personal
- No requiere configuración adicional
- Archivo: `gastos.db`

### PostgreSQL (Producción)
```bash
# Descomentar servicio en docker-compose.yml
docker-compose --profile production up -d

# O configurar manualmente
DATABASE_URL=postgresql+psycopg://usuario:clave@localhost:5432/gastos_db
```

## 🔐 Seguridad

- ✅ Nunca commitear `.env` con tokens reales
- ✅ Usar usuario no-root en Docker
- ✅ Validación de inputs
- ✅ Manejo de errores robusto
- ✅ Logging de eventos importantes

## 🐛 Solución de Problemas

### Bot no responde
```bash
# Verificar logs
docker-compose logs -f bot

# Verificar token
echo $TELEGRAM_TOKEN
```

### Error de base de datos
```bash
# Recrear base de datos
rm gastos.db
docker-compose restart
```

### Problemas de encoding
```bash
# Asegurar UTF-8 en archivos
# Agregar: # -*- coding: utf-8 -*-
```

## 🚀 Mejoras Futuras

- [ ] Soporte multi-usuario con límites
- [ ] Metas de ahorro
- [ ] Notificaciones cuando te acerques al límite
- [ ] Categorías personalizadas por usuario
- [ ] Gráficas de tendencias mensuales
- [ ] Exportar reportes en PDF
- [ ] Integración con bancos (API)
- [ ] Reconocimiento de voz para gastos
- [ ] Dashboard web
- [ ] Compartir gastos con familia

## 📝 Mejoras Implementadas

### ✅ Versión Mejorada (app_mejorado.py)

1. **Corrección crítica**: Comando `/meta` ahora SÍ guarda el presupuesto
2. **Mejor UX**: Mensajes con emojis y formato Markdown
3. **Manejo de errores**: Try-catch en todos los comandos
4. **Logging**: Sistema de logs para debugging
5. **Nuevo comando**: `/lista` para ver gastos recientes
6. **Nuevo comando**: `/ayuda` con guía detallada
7. **Validaciones**: Mejor validación de datos
8. **Mensajes informativos**: Más claros y útiles
9. **Paths temporales**: Uso de /tmp/ en Docker
10. **Helper function**: `get_or_create_user()` para evitar duplicación

## 🤝 Contribuir

1. Fork el proyecto
2. Crea tu rama (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add: nueva característica'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 🔒 Seguridad

**El bot es privado por defecto.** Un `outer_middleware` de aiogram intercepta
cada mensaje antes de resolver filtros y handlers: si el `chat_id` no está en
`ALLOWED_CHAT_IDS`, la petición se descarta y nunca toca la lógica del bot.

**Falla cerrado.** Si `ALLOWED_CHAT_IDS` está vacía o mal formada, no entra
nadie. Es preferible un bot que no responde a uno que queda abierto por un
descuido de configuración, porque cualquiera que lo encuentre podría escribir en
la base de datos y recibir los reportes.

**Rechazo silencioso.** El bot no responde absolutamente nada a un chat no
autorizado. Un mensaje de rechazo —incluso uno genérico como "acceso denegado"—
le confirma a quien sondea que el bot existe, que está activo y que implementa
control de acceso. Eso es un oráculo que reduce su trabajo de reconocimiento.
Sin respuesta, el bot es indistinguible de uno apagado o inexistente.

El intento sí queda registrado localmente (`chat_id` y `username`) para poder
auditar quién trató de entrar.

El reporte semanal programado aplica la misma lista: un usuario que quedó
registrado en la base antes de activar la lista blanca deja de recibir mensajes.

**Manejo de secretos.** El archivo `.env` está excluido en `.gitignore` y nunca
debe subirse al repositorio. La plantilla versionada es `.env.example`, que solo
contiene valores de ejemplo. Si alguna vez expones tu token, revócalo de
inmediato con `/revoke` en @BotFather.

**Datos personales.** La base de datos (`data/`) y los logs (`logs/`) están
excluidos del control de versiones: contienen los gastos reales del usuario.

**Archivos generados.** Los reportes en Excel y las gráficas se envían desde
memoria (`BufferedInputFile`), sin escribirse en disco. Así se evita que dos
usuarios concurrentes compartan un archivo temporal con la información del otro.

## 📄 Licencia

Distribuido bajo licencia MIT. Ver el archivo [LICENSE](LICENSE).

## 👤 Autor

Steven Suaza Hernández — [@SuazaBrayan9](https://github.com/SuazaBrayan9)

## 🙏 Agradecimientos

- [Aiogram](https://github.com/aiogram/aiogram) - Framework de Telegram
- [SQLAlchemy](https://www.sqlalchemy.org/) - ORM
- [Pandas](https://pandas.pydata.org/) - Análisis de datos

---

⭐ Si te gusta el proyecto, ¡dale una estrella!