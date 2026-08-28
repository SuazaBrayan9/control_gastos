# -*- coding: utf-8 -*-
import logging
import re, os, pytz, unicodedata
from datetime import datetime, date
from decimal import Decimal, InvalidOperation
from dotenv import load_dotenv


load_dotenv()
logger = logging.getLogger(__name__)
TZ = os.getenv("TIMEZONE", "America/Bogota")


def parse_allowed_ids(raw: str) -> set[int]:
    """Convierte "123,456" en {123, 456}. Ignora entradas vacías o no numéricas."""
    ids: set[int] = set()
    for chunk in raw.replace(" ", "").split(","):
        if not chunk:
            continue
        try:
            ids.add(int(chunk))
        except ValueError:
            logger.warning("ALLOWED_CHAT_IDS: se ignora el valor no numérico %r", chunk)
    return ids


# Chats autorizados. Se resuelve una sola vez al importar el módulo.
ALLOWED_CHAT_IDS: set[int] = parse_allowed_ids(os.getenv("ALLOWED_CHAT_IDS", ""))


def remove_accents(text: str) -> str:
    """Remueve tildes y acentos de un texto para normalización"""
    # Normaliza el texto a NFD (descompone caracteres acentuados)
    nfd = unicodedata.normalize('NFD', text)
    # Filtra solo caracteres que no son marcas diacríticas
    return ''.join(char for char in nfd if unicodedata.category(char) != 'Mn')


# --- CATEGORÍAS VÁLIDAS (fuente única de verdad) ---
CATEGORIES = [
    # ALIMENTACIÓN Y BEBIDAS
    "comida", "supermercado", "mercado", "restaurante", "cafeteria",
    "panaderia", "carniceria", "fruteria", "bebidas", "licores",
    "postres", "helados", "snacks", "domicilio", "rappi",
    
    # TRANSPORTE Y MOVILIDAD
    "transporte", "uber", "taxi", "bus", "metro",
    "combustible", "gasolina", "diesel", "parqueadero", "parqueo",
    "peajes", "mantenimiento_vehiculo", "lavado_auto", "mecanico", "llantas",
    "soat", "seguro_vehiculo", "impuesto_vehiculo", "grua",
    
    # VIVIENDA Y HOGAR
    "arriendo", "renta", "vivienda", "hipoteca", "cuota_casa",
    "hogar", "muebles", "decoracion", "electrodomesticos", "ferreteria",
    "jardineria", "plantas", "pintura", "reparaciones", "plomeria",
    "electricidad_casa", "limpieza_hogar", "productos_limpieza",
    
    # SERVICIOS BÁSICOS
    "servicios", "energia", "luz", "agua", "gas",
    "internet", "telefono", "celular", "tv_cable", "tv_satelital",
    
    # SALUD Y BIENESTAR
    "salud", "medico", "doctor", "hospital", "clinica",
    "farmacia", "medicinas", "laboratorio", "examenes", "odontologia",
    "oftalmologia", "psicologia", "terapia", "salud_mental", "spa",
    "masajes", "quiropractico", "nutricionista", "vacunas",
    
    # EDUCACIÓN Y DESARROLLO
    "educacion", "colegio", "universidad", "curso", "capacitacion",
    "libros", "papeleria", "utiles", "matricula", "pension",
    "material_estudio", "educacion_online", "udemy", "platzi",
    "idiomas", "tutoria",
    
    # TECNOLOGÍA Y ELECTRÓNICA
    "tecnologia", "computador", "laptop", "pc", "tablet",
    "celular_compra", "telefono_compra", "accesorios_tech", "cargador", "audifonos",
    "software", "apps", "videojuegos", "consola", "streaming_tech",
    "reparacion_tech", "impresora", "disco_duro", "memoria",
    
    # ENTRETENIMIENTO Y OCIO
    "ocio", "entretenimiento", "cine", "teatro", "concierto",
    "museo", "parque", "eventos", "fiesta", "bar",
    "discoteca", "karaoke", "juegos", "casino", "apuestas",
    
    # SUSCRIPCIONES Y STREAMING
    "suscripciones", "streaming", "netflix", "spotify", "amazon_prime",
    "hbo", "disney", "youtube_premium", "apple_music", "deezer",
    "crunchyroll", "twitch",
    
    # DEPORTE Y FITNESS
    "deporte", "gym", "gimnasio", "fitness", "yoga",
    "pilates", "crossfit", "natacion", "futbol", "tenis",
    "golf", "running", "ciclismo", "artes_marciales", "box",
    "suplementos", "proteina", "equipo_deportivo",
    
    # BELLEZA Y CUIDADO PERSONAL
    "belleza", "peluqueria", "salon", "barberia", "uñas",
    "manicure", "pedicure", "facial", "depilacion", "maquillaje",
    "cosmeticos", "perfume", "cremas", "cuidado_piel", "skincare",
    
    # ROPA Y ACCESORIOS
    "ropa", "vestimenta", "zapatos", "calzado", "accesorios",
    "bolsos", "carteras", "joyas", "relojes", "gafas",
    "lenceria", "ropa_interior", "ropa_deportiva", "uniformes",
    
    # MASCOTAS
    "mascotas", "veterinario", "comida_mascotas", "medicinas_mascotas",
    "juguetes_mascotas", "grooming", "guarderia_mascotas", "accesorios_mascotas",
    
    # FINANZAS Y LEGALES
    "banco", "comisiones", "cajero", "transferencias", "impuestos",
    "impuesto_predial", "impuesto_renta", "contador", "abogado", "notaria",
    "seguros", "seguro_vida", "seguro_salud", "seguro_hogar",
    "prestamo", "credito", "tarjeta_credito", "deuda",
    
    # REGALOS Y SOCIALES
    "regalos", "flores", "tarjetas", "cumpleaños", "navidad",
    "aniversario", "boda", "baby_shower", "graduacion",
    
    # DONACIONES Y CARIDAD
    "donaciones", "caridad", "ong", "iglesia", "limosna",
    
    # VIAJES Y TURISMO
    "viajes", "avion", "hotel", "hostal", "airbnb",
    "tours", "excursion", "visa", "pasaporte", "maletas",
    "seguro_viaje", "cambio_moneda",
    
    # TRABAJO Y OFICINA
    "oficina", "herramientas", "equipamiento", "uniformes_trabajo",
    "transporte_trabajo", "almuerzo_trabajo", "cafe_trabajo",
    
    # INVERSIONES
    "inversiones", "acciones", "crypto", "criptomonedas", "bitcoin",
    "fondos", "cdts", "ahorro",
    
    # EMERGENCIAS
    "emergencia", "urgencia", "imprevisto",
    
    # OTROS
    "otros", "varios", "miscelaneos"
]

# --- ALIAS: sinónimos que se resuelven a una categoría válida ---
ALIASES = {
    # COMIDA - Muchos más alias
    "alimentos": "comida", "food": "comida", "almuerzo": "comida",
    "desayuno": "comida", "cena": "comida", "comidas": "comida",
    "super": "supermercado", "supermercados": "supermercado",
    "market": "supermercado", "exito": "supermercado", "carrefour": "supermercado",
    "d1": "supermercado", "justo_y_bueno": "supermercado", "ara": "supermercado",
    "tienda": "mercado", "mini_market": "mercado", "abastos": "mercado",
    "rest": "restaurante", "restaurantes": "restaurante", "restaurant": "restaurante",
    "cafe": "cafeteria", "cafeterias": "cafeteria", "starbucks": "cafeteria",
    "juan_valdez": "cafeteria", "oma": "cafeteria",
    "pan": "panaderia", "panderia": "panaderia",
    "frutas": "fruteria", "verduras": "fruteria", "fruver": "fruteria",
    "carne": "carniceria", "carnes": "carniceria",
    "trago": "licores", "alcohol": "licores", "cerveza": "licores",
    "vino": "licores", "whisky": "licores", "aguardiente": "licores",
    "postre": "postres", "dulces": "postres", "dulce": "postres",
    "helado": "helados", "ice_cream": "helados",
    "snack": "snacks", "paquetes": "snacks", "mecato": "snacks",
    "delivery": "domicilio", "pedido": "domicilio", "pedidos": "domicilio",
    "rappi": "rappi", "didi_food": "domicilio", "ifood": "domicilio",
    
    # TRANSPORTE - Expandido
    "transporte": "transporte", "movilidad": "transporte",
    "uber": "uber", "didi": "taxi", "taxi": "taxi",
    "cabify": "taxi", "beat": "taxi", "indriver": "taxi",
    "bus": "bus", "autobus": "bus", "buseta": "bus", "colectivo": "bus",
    "sitp": "bus", "transmilenio": "bus", "mio": "bus",
    "metro": "metro", "tren": "metro", "subte": "metro",
    "gasolina": "combustible", "gas": "combustible", "diesel": "combustible",
    "acpm": "diesel", "extra": "gasolina", "corriente": "gasolina",
    "parqueo": "parqueadero", "parking": "parqueadero", "estacionamiento": "parqueadero",
    "peaje": "peajes", "toll": "peajes",
    "mecanica": "mecanico", "taller": "mecanico", "reparacion_carro": "mantenimiento_vehiculo",
    "lavado": "lavado_auto", "car_wash": "lavado_auto",
    "cambio_aceite": "mantenimiento_vehiculo", "alineacion": "mantenimiento_vehiculo",
    
    # VIVIENDA
    "renta": "arriendo", "alquiler": "arriendo", "rent": "arriendo",
    "administracion": "arriendo", "canon": "arriendo",
    "casa": "vivienda", "apartamento": "vivienda", "apto": "vivienda",
    "credito_casa": "hipoteca", "prestamo_vivienda": "hipoteca",
    "mueble": "muebles", "sofa": "muebles", "cama": "muebles",
    "silla": "muebles", "mesa": "muebles", "closet": "muebles",
    "deco": "decoracion", "cuadros": "decoracion", "cortinas": "decoracion",
    "nevera": "electrodomesticos", "lavadora": "electrodomesticos",
    "estufa": "electrodomesticos", "horno": "electrodomesticos",
    "microondas": "electrodomesticos", "licuadora": "electrodomesticos",
    "ferreteria": "ferreteria", "herramientas_casa": "ferreteria",
    "plantas": "jardineria", "jardin": "jardineria", "macetas": "jardineria",
    "limpieza": "limpieza_hogar", "aseo": "limpieza_hogar",
    "detergente": "productos_limpieza", "jabon": "productos_limpieza",
    "cloro": "productos_limpieza", "desinfectante": "productos_limpieza",
    
    # SERVICIOS
    "luz": "energia", "electricidad": "energia", "epm": "energia",
    "codensa": "energia", "enel": "energia",
    "acueducto": "agua", "alcantarillado": "agua",
    "gas_natural": "gas", "cilindro": "gas",
    "wifi": "internet", "internet": "internet", "fibra": "internet",
    "claro": "telefono", "movistar": "telefono", "tigo": "telefono",
    "wom": "telefono", "virgin": "telefono",
    "celular": "telefono", "movil": "telefono", "prepago": "telefono",
    "cable": "tv_cable", "directv": "tv_satelital", "dish": "tv_satelital",
    
    # SALUD
    "doctor": "medico", "doctora": "medico", "consulta": "medico",
    "cita_medica": "medico", "medico_general": "medico",
    "eps": "salud", "medicina_prepagada": "salud", "seguro_medico": "salud",
    "medicamentos": "medicinas", "remedios": "medicinas", "drogas": "farmacia",
    "lab": "laboratorio", "analisis": "examenes", "rayos_x": "examenes",
    "ecografia": "examenes", "resonancia": "examenes",
    "dentista": "odontologia", "dientes": "odontologia", "ortodoncia": "odontologia",
    "brackets": "odontologia", "limpieza_dental": "odontologia",
    "ojos": "oftalmologia", "lentes": "oftalmologia", "gafas_formula": "oftalmologia",
    "psicologo": "psicologia", "psiquiatra": "psicologia",
    "terapia": "terapia", "consejeria": "terapia",
    "spa": "spa", "relajacion": "spa",
    
    # EDUCACIÓN
    "edu": "educacion", "estudio": "educacion", "estudios": "educacion",
    "cole": "colegio", "escuela": "colegio",
    "u": "universidad", "uni": "universidad", "carrera": "universidad",
    "curso": "capacitacion", "seminario": "capacitacion", "taller": "capacitacion",
    "libro": "libros", "ebook": "libros", "amazon_libros": "libros",
    "cuaderno": "papeleria", "lapiz": "papeleria", "esfero": "papeleria",
    "udemy": "educacion_online", "coursera": "educacion_online",
    "platzi": "educacion_online", "crehana": "educacion_online",
    "ingles": "idiomas", "frances": "idiomas", "aleman": "idiomas",
    
    # TECNOLOGÍA
    "tech": "tecnologia", "electronica": "tecnologia",
    "computador": "laptop", "portatil": "laptop", "mac": "laptop",
    "macbook": "laptop", "notebook": "laptop",
    "pc": "computador", "desktop": "computador", "torre": "computador",
    "ipad": "tablet", "samsung_tab": "tablet",
    "iphone": "celular_compra", "samsung": "celular_compra",
    "xiaomi": "celular_compra", "huawei": "celular_compra",
    "airpods": "audifonos", "auriculares": "audifonos", "headphones": "audifonos",
    "ps5": "consola", "ps4": "consola", "xbox": "consola",
    "nintendo": "consola", "switch": "consola",
    "juego": "videojuegos", "game": "videojuegos", "steam": "videojuegos",
    "app": "apps", "aplicacion": "apps", "suscripcion_app": "apps",
    
    # ENTRETENIMIENTO
    "pelicula": "cine", "movie": "cine", "cinema": "cine",
    "cinepolis": "cine", "cinemark": "cine", "procinal": "cine",
    "obra": "teatro", "musical": "teatro",
    "show": "concierto", "recital": "concierto",
    "museo": "museo", "exposicion": "museo",
    "parque": "parque", "parques": "parque", "atracciones": "parque",
    "evento": "eventos", "evento_social": "eventos",
    "rumba": "discoteca", "disco": "discoteca", "club": "discoteca",
    
    # SUSCRIPCIONES
    "netflix": "netflix", "nflx": "netflix",
    "spotify": "spotify", "music": "spotify",
    "prime": "amazon_prime", "amazon": "amazon_prime",
    "hbo": "hbo", "hbo_max": "hbo",
    "disney": "disney", "disney_plus": "disney",
    "youtube": "youtube_premium", "yt_premium": "youtube_premium",
    "apple": "apple_music", "itunes": "apple_music",
    
    # DEPORTE
    "gym": "gimnasio", "gimnasio": "gimnasio", "gym_class": "gimnasio",
    "bodytech": "gimnasio", "smartfit": "gimnasio",
    "crossfit": "crossfit", "box": "crossfit",
    "yoga": "yoga", "pilates": "pilates",
    "piscina": "natacion", "natacion": "natacion",
    "fut": "futbol", "soccer": "futbol", "cancha": "futbol",
    "suplemento": "suplementos", "proteinas": "proteina",
    "vitaminas": "suplementos", "creatina": "suplementos",
    
    # BELLEZA
    "pelo": "peluqueria", "corte": "peluqueria", "peluquero": "peluqueria",
    "salon_belleza": "salon", "estetica": "salon",
    "barbero": "barberia", "barber": "barberia",
    "nails": "uñas", "manicura": "manicure", "pedicura": "pedicure",
    "mascarilla": "facial", "limpieza_facial": "facial",
    "depilacion": "depilacion", "laser": "depilacion", "cera": "depilacion",
    "makeup": "maquillaje", "cosmetico": "cosmeticos",
    "perfume": "perfume", "fragancia": "perfume", "colonia": "perfume",
    "crema": "cremas", "locion": "cremas", "hidratante": "cremas",
    
    # ROPA
    "ropa": "ropa", "vestido": "ropa", "camisa": "ropa",
    "pantalon": "ropa", "jeans": "ropa", "falda": "ropa",
    "zapato": "zapatos", "tenis": "zapatos", "botas": "zapatos",
    "sandalias": "zapatos", "tacones": "zapatos",
    "bolso": "bolsos", "mochila": "bolsos", "maleta": "bolsos",
    "cartera": "carteras", "billetera": "carteras",
    "collar": "joyas", "anillo": "joyas", "pulsera": "joyas",
    "aretes": "joyas", "cadena": "joyas",
    "reloj": "relojes", "smartwatch": "relojes",
    "lentes": "gafas", "lentes_sol": "gafas", "sunglasses": "gafas",
    
    # MASCOTAS
    "perro": "mascotas", "gato": "mascotas", "mascota": "mascotas",
    "vet": "veterinario", "veterinaria": "veterinario",
    "concentrado": "comida_mascotas", "purina": "comida_mascotas",
    "medicamento_mascota": "medicinas_mascotas",
    "juguete_perro": "juguetes_mascotas", "juguete_gato": "juguetes_mascotas",
    "peluqueria_perro": "grooming", "baño_perro": "grooming",
    
    # FINANZAS
    "comision": "comisiones", "fee": "comisiones", "cargo": "comisiones",
    "retiro": "cajero", "atm": "cajero",
    "transfer": "transferencias", "envio_dinero": "transferencias",
    "tax": "impuestos", "taxes": "impuestos",
    "predial": "impuesto_predial", "vehiculo_impuesto": "impuesto_vehiculo",
    "declaracion": "impuesto_renta", "renta": "impuesto_renta",
    "abogado": "abogado", "legal": "abogado",
    "notaria": "notaria", "escritura": "notaria",
    "seguro": "seguros", "insurance": "seguros",
    "poliza": "seguros", "aseguradora": "seguros",
    "prestamo": "prestamo", "loan": "prestamo",
    "credito": "credito", "cuota": "credito",
    "tc": "tarjeta_credito", "tarjeta": "tarjeta_credito",
    
    # REGALOS
    "regalo": "regalos", "gift": "regalos", "presente": "regalos",
    "flores": "flores", "ramo": "flores",
    "cumple": "cumpleaños", "birthday": "cumpleaños",
    
    # DONACIONES
    "donacion": "donaciones", "ayuda": "donaciones",
    "caridad": "caridad", "beneficencia": "caridad",
    
    # VIAJES
    "viaje": "viajes", "trip": "viajes", "vacaciones": "viajes",
    "vuelo": "avion", "tiquete": "avion", "pasaje": "avion",
    "hotel": "hotel", "hospedaje": "hotel", "alojamiento": "hotel",
    "hostal": "hostal", "posada": "hostal",
    "tour": "tours", "excursion": "excursion",
    
    # INVERSIONES
    "inversion": "inversiones", "acciones": "acciones",
    "bitcoin": "crypto", "eth": "crypto", "cripto": "criptomonedas",
    "binance": "crypto", "coinbase": "crypto",
    "ahorro": "ahorro", "ahorros": "ahorro",
    
    # EMERGENCIAS
    "emergencia": "emergencia", "urgencia": "urgencia",
    "imprevisto": "imprevisto", "extra": "imprevisto",
}

def normalize_category(cat: str) -> str:
    """Normaliza la categoría usando alias y removiendo tildes"""
    cat = cat.lower().strip()
    # Remover tildes para flexibilidad (tecnología = tecnologia)
    cat_sin_tildes = remove_accents(cat)
    
    # Buscar primero con tildes, luego sin tildes
    if cat in ALIASES:
        return ALIASES[cat]
    elif cat_sin_tildes in ALIASES:
        return ALIASES[cat_sin_tildes]
    elif cat in CATEGORIES:
        return cat
    elif cat_sin_tildes in CATEGORIES:
        return cat_sin_tildes
    else:
        return cat


def now_local():
    """Retorna datetime actual en zona horaria configurada"""
    tz = pytz.timezone(TZ)
    return datetime.now(tz)


def parse_gasto_args(text: str):
    """Parsea argumentos del comando /gasto"""
    # /gasto <categoria> <monto> [nota]
    parts = text.split(maxsplit=3)
    if len(parts) < 3:
        raise ValueError("Uso: /gasto <categoria> <monto> [nota]")
    _, cat, monto, *rest = parts
    note = rest[0] if rest else None

    cat = normalize_category(cat)
    if cat not in CATEGORIES:
        raise ValueError(f"Categoría inválida: '{cat}'. Usa /categorias para ver opciones.")

    try:
        amt = Decimal(str(monto).replace(",", "."))
        if amt <= 0:
            raise ValueError
    except (InvalidOperation, ValueError):
        raise ValueError("Monto inválido. Ej: 5000 o 12.50")

    return cat, float(amt), note


def month_bounds(dt: datetime):
    """Retorna fecha inicio y fin del mes"""
    start = date(dt.year, dt.month, 1)
    if dt.month == 12:
        end = date(dt.year+1, 1, 1)
    else:
        end = date(dt.year, dt.month+1, 1)
    return start, end