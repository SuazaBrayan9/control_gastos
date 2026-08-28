#!/bin/bash

# Script de utilidades para el Bot de Gastos
# Uso: ./bot_utils.sh [comando]

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

function print_header() {
    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${GREEN}  $1${NC}"
    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
}

function print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

function print_error() {
    echo -e "${RED}❌ $1${NC}"
}

function print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

# Verificar que existe docker-compose
function check_docker() {
    if ! command -v docker-compose &> /dev/null; then
        print_error "docker-compose no está instalado"
        exit 1
    fi
}

# Inicio del bot
function start_bot() {
    print_header "Iniciando Bot de Gastos"
    
    if [ ! -f .env ]; then
        print_error "Archivo .env no encontrado"
        print_warning "Copia .env.example a .env y configura tu TELEGRAM_TOKEN"
        exit 1
    fi
    
    check_docker
    docker-compose up -d
    print_success "Bot iniciado correctamente"
    echo ""
    echo "Ver logs: ./bot_utils.sh logs"
    echo "Detener: ./bot_utils.sh stop"
}

# Detener el bot
function stop_bot() {
    print_header "Deteniendo Bot"
    check_docker
    docker-compose down
    print_success "Bot detenido"
}

# Reiniciar el bot
function restart_bot() {
    print_header "Reiniciando Bot"
    check_docker
    docker-compose restart
    print_success "Bot reiniciado"
}

# Ver logs
function show_logs() {
    print_header "Logs del Bot"
    check_docker
    docker-compose logs -f --tail=50 bot
}

# Ver estado
function show_status() {
    print_header "Estado del Bot"
    check_docker
    docker-compose ps
    echo ""
    if docker-compose ps | grep -q "Up"; then
        print_success "Bot está corriendo"
    else
        print_error "Bot está detenido"
    fi
}

# Backup de la base de datos
function backup_db() {
    print_header "Backup de Base de Datos"
    
    timestamp=$(date +%Y%m%d_%H%M%S)
    backup_dir="backups"
    mkdir -p "$backup_dir"
    
    if [ -f "data/gastos.db" ]; then
        cp "data/gastos.db" "$backup_dir/gastos_$timestamp.db"
        print_success "Backup creado: $backup_dir/gastos_$timestamp.db"
    elif [ -f "gastos.db" ]; then
        cp "gastos.db" "$backup_dir/gastos_$timestamp.db"
        print_success "Backup creado: $backup_dir/gastos_$timestamp.db"
    else
        print_error "No se encontró la base de datos"
        exit 1
    fi
}

# Restaurar base de datos
function restore_db() {
    print_header "Restaurar Base de Datos"
    
    if [ -z "$1" ]; then
        print_error "Uso: ./bot_utils.sh restore <archivo_backup>"
        exit 1
    fi
    
    if [ ! -f "$1" ]; then
        print_error "Archivo no encontrado: $1"
        exit 1
    fi
    
    print_warning "¿Estás seguro? Esto sobrescribirá la BD actual (s/n)"
    read -r response
    
    if [ "$response" = "s" ]; then
        cp "$1" "data/gastos.db" || cp "$1" "gastos.db"
        print_success "Base de datos restaurada"
        print_warning "Reinicia el bot para aplicar cambios"
    else
        print_warning "Operación cancelada"
    fi
}

# Ver estadísticas de la BD
function show_stats() {
    print_header "Estadísticas de la Base de Datos"
    
    db_file="data/gastos.db"
    if [ ! -f "$db_file" ]; then
        db_file="gastos.db"
    fi
    
    if [ ! -f "$db_file" ]; then
        print_error "Base de datos no encontrada"
        exit 1
    fi
    
    echo "📊 Usuarios registrados:"
    sqlite3 "$db_file" "SELECT COUNT(*) FROM users;"
    
    echo "💰 Total de gastos registrados:"
    sqlite3 "$db_file" "SELECT COUNT(*) FROM expenses;"
    
    echo "💵 Suma total gastada:"
    sqlite3 "$db_file" "SELECT ROUND(SUM(amount), 2) FROM expenses;"
    
    echo "📅 Presupuestos configurados:"
    sqlite3 "$db_file" "SELECT COUNT(*) FROM budgets;"
}

# Limpiar datos de prueba
function clean_test_data() {
    print_header "Limpiar Datos de Prueba"
    
    print_warning "¿Eliminar TODOS los gastos? (s/n)"
    read -r response
    
    if [ "$response" = "s" ]; then
        db_file="data/gastos.db"
        if [ ! -f "$db_file" ]; then
            db_file="gastos.db"
        fi
        
        sqlite3 "$db_file" "DELETE FROM expenses;"
        sqlite3 "$db_file" "DELETE FROM budgets;"
        print_success "Datos limpiados (usuarios se mantienen)"
    else
        print_warning "Operación cancelada"
    fi
}

# Rebuild completo
function rebuild() {
    print_header "Rebuild Completo"
    check_docker
    docker-compose down
    docker-compose build --no-cache
    docker-compose up -d
    print_success "Rebuild completado"
}

# Verificar configuración
function check_config() {
    print_header "Verificando Configuración"
    
    # Verificar .env
    if [ -f .env ]; then
        print_success ".env encontrado"
        
        if grep -q "tu_token_aqui" .env; then
            print_error "TELEGRAM_TOKEN no configurado en .env"
        else
            print_success "TELEGRAM_TOKEN configurado"
        fi
    else
        print_error ".env no encontrado"
        print_warning "Copia .env.example a .env"
    fi
    
    # Verificar archivos necesarios
    required_files=("app.py" "db.py" "models.py" "utils.py" "reports.py" "scheduler.py" "requirements.txt")
    
    for file in "${required_files[@]}"; do
        if [ -f "$file" ]; then
            print_success "$file encontrado"
        else
            print_error "$file NO encontrado"
        fi
    done
}

# Instalar dependencias localmente
function install_local() {
    print_header "Instalando Dependencias Localmente"
    
    if [ ! -d "venv" ]; then
        print_warning "Creando entorno virtual..."
        python3 -m venv venv
    fi
    
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt
    print_success "Dependencias instaladas"
    print_warning "Activa el entorno: source venv/bin/activate"
}

# Ejecutar localmente
function run_local() {
    print_header "Ejecutando Bot Localmente"
    
    if [ ! -f .env ]; then
        print_error "Archivo .env no encontrado"
        exit 1
    fi
    
    if [ -d "venv" ]; then
        source venv/bin/activate
    fi
    
    python app.py
}

# Ayuda
function show_help() {
    print_header "Bot de Gastos - Utilidades"
    echo ""
    echo "Uso: ./bot_utils.sh [comando]"
    echo ""
    echo "Comandos disponibles:"
    echo ""
    echo "  🚀 Ejecución:"
    echo "     start          - Iniciar bot con Docker"
    echo "     stop           - Detener bot"
    echo "     restart        - Reiniciar bot"
    echo "     logs           - Ver logs en tiempo real"
    echo "     status         - Ver estado del bot"
    echo ""
    echo "  💾 Base de Datos:"
    echo "     backup         - Crear backup de la BD"
    echo "     restore <file> - Restaurar backup"
    echo "     stats          - Ver estadísticas"
    echo "     clean          - Limpiar datos de prueba"
    echo ""
    echo "  🛠️  Desarrollo:"
    echo "     install        - Instalar dependencias locales"
    echo "     local          - Ejecutar bot localmente"
    echo "     rebuild        - Rebuild completo Docker"
    echo "     check          - Verificar configuración"
    echo ""
    echo "  ℹ️  Información:"
    echo "     help           - Mostrar esta ayuda"
    echo ""
    echo "Ejemplos:"
    echo "  ./bot_utils.sh start"
    echo "  ./bot_utils.sh backup"
    echo "  ./bot_utils.sh restore backups/gastos_20241030.db"
}

# Main
case "${1:-help}" in
    start)
        start_bot
        ;;
    stop)
        stop_bot
        ;;
    restart)
        restart_bot
        ;;
    logs)
        show_logs
        ;;
    status)
        show_status
        ;;
    backup)
        backup_db
        ;;
    restore)
        restore_db "$2"
        ;;
    stats)
        show_stats
        ;;
    clean)
        clean_test_data
        ;;
    rebuild)
        rebuild
        ;;
    check)
        check_config
        ;;
    install)
        install_local
        ;;
    local)
        run_local
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        print_error "Comando desconocido: $1"
        echo ""
        show_help
        exit 1
        ;;
esac