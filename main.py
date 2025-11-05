"""
Aplicación principal para automatización de publicaciones en Facebook e Instagram.
Autor: Sistema de Automatización
Versión: 1.0.0
Compatible con Graph API v24.0
"""

import sys
import argparse
import logging
from pathlib import Path

from config import Config
from scheduler import ContentScheduler

# Configurar logging
def setup_logging(verbose: bool = False):
    """Configura el sistema de logging"""
    log_level = logging.DEBUG if verbose else logging.INFO
    
    # Crear directorio de logs si no existe
    Path(Config.LOG_DIR).mkdir(parents=True, exist_ok=True)
    
    # Configurar formato
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'
    
    # Configurar handlers
    handlers = [
        logging.StreamHandler(sys.stdout),  # Consola
        logging.FileHandler(Config.LOG_FILE, encoding='utf-8')  # Archivo
    ]
    
    logging.basicConfig(
        level=log_level,
        format=log_format,
        datefmt=date_format,
        handlers=handlers
    )

def print_banner():
    """Imprime el banner de la aplicación"""
    banner = """
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║   📱 AUTOMATIZACIÓN DE PUBLICACIONES                          ║
║   Facebook & Instagram Stories                                ║
║   Graph API v24.0                                             ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def validate_setup():
    """Valida que la configuración esté completa"""
    print("🔍 Validando configuración...")
    
    if not Config.validate_config():
        print("\n❌ ERROR: Configuración incompleta")
        print("\n📝 Pasos para configurar:")
        print("   1. Edita el archivo config.py")
        print("   2. Configura tu FACEBOOK_ACCESS_TOKEN")
        print("   3. Configura los IDs de tus páginas/cuentas")
        print("\n💡 Consulta el README.md para más detalles")
        return False
    
    print("✅ Configuración válida\n")
    return True

def run_once():
    """Ejecuta un solo ciclo de publicación"""
    scheduler = ContentScheduler()
    scheduler.run_once()

def run_continuous(interval: int):
    """Ejecuta el scheduler de forma continua"""
    scheduler = ContentScheduler()
    scheduler.run_continuous(check_interval=interval)

def test_connection():
    """Prueba la conexión con las APIs"""
    print("🔌 Probando conexión con APIs...\n")
    
    import requests
    from config import Config
    
    # Probar cada página de Facebook
    print("📘 Facebook Pages:")
    for page_name, page_data in Config.FACEBOOK_PAGES.items():
        print(f"\n   Probando: {page_name}")
        try:
            url = f"https://graph.facebook.com/{Config.GRAPH_API_VERSION}/{page_data['id']}"
            params = {'access_token': page_data['access_token'], 'fields': 'name,id'}
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                print(f"      ✅ Conectado: {data.get('name', 'N/A')}")
                print(f"      ID: {data.get('id', 'N/A')}")
            else:
                print(f"      ❌ Error: {response.status_code}")
                print(f"      {response.text[:200]}")
        except Exception as e:
            print(f"      ❌ Error: {str(e)}")
    
    # Probar cada cuenta de Instagram
    print("\n\n📷 Instagram Accounts:")
    for username, account_data in Config.INSTAGRAM_ACCOUNTS.items():
        print(f"\n   Probando: {username}")
        try:
            url = f"https://graph.facebook.com/{Config.GRAPH_API_VERSION}/{account_data['id']}"
            params = {'access_token': account_data['access_token'], 'fields': 'username,id'}
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                print(f"      ✅ Conectado: @{data.get('username', 'N/A')}")
                print(f"      ID: {data.get('id', 'N/A')}")
            else:
                print(f"      ❌ Error: {response.status_code}")
                print(f"      {response.text[:200]}")
        except Exception as e:
            print(f"      ❌ Error: {str(e)}")
    
    print("\n\n📊 Resumen de cuentas configuradas:")
    print(f"   Facebook: {len(Config.FACEBOOK_PAGES)} páginas")
    for page_name in Config.FACEBOOK_PAGES:
        print(f"      - {page_name}")
    print(f"   Instagram: {len(Config.INSTAGRAM_ACCOUNTS)} cuentas")
    for username in Config.INSTAGRAM_ACCOUNTS:
        print(f"      - {username}")

def reset_state():
    """Resetea el estado del scheduler"""
    print("🔄 Reseteando estado del scheduler...")
    scheduler = ContentScheduler()
    scheduler.reset_state()
    print("✅ Estado reseteado exitosamente")

def show_status():
    """Muestra el estado actual del sistema"""
    print("📊 Estado del sistema:\n")
    
    scheduler = ContentScheduler()
    
    # Cargar stories
    all_stories = scheduler.load_all_stories()
    
    print(f"📂 Stories cargadas:")
    print(f"   Facebook: {len(all_stories['facebook'])}")
    print(f"   Instagram: {len(all_stories['instagram'])}")
    print(f"   Total: {len(all_stories['facebook']) + len(all_stories['instagram'])}")
    
    # Stories pendientes
    pending = scheduler.get_pending_stories(all_stories)
    print(f"\n⏰ Stories pendientes de publicación: {len(pending)}")
    
    # Stories publicadas
    print(f"\n✅ Stories publicadas: {len(scheduler.published_stories)}")
    
    if pending:
        print("\n📋 Próximas publicaciones:")
        for i, story in enumerate(pending[:5], 1):  # Mostrar solo las primeras 5
            scheduled = story['scheduled_datetime'].strftime('%d/%m/%Y %H:%M')
            print(f"   {i}. {story['platform'].upper()} - {story['cuenta']} - {scheduled}")
        
        if len(pending) > 5:
            print(f"   ... y {len(pending) - 5} más")

def clean_old_state():
    """Limpia stories antiguas del estado (más de 7 días)"""
    print("\n🧹 Limpiando estado de stories antiguas...")
    
    scheduler = ContentScheduler()
    from datetime import datetime, timedelta
    import pytz
    
    now = datetime.now(pytz.timezone(Config.TIMEZONE))
    cutoff_date = now - timedelta(days=7)
    
    original_count = len(scheduler.published_stories)
    cleaned_count = 0
    
    # Filtrar stories antiguas
    new_state = {}
    for story_id, story_data in scheduler.published_stories.items():
        try:
            published_at_str = story_data.get('published_at')
            if not published_at_str:
                # Si no tiene fecha, mantenerla por seguridad
                new_state[story_id] = story_data
                continue
            
            published_at = datetime.fromisoformat(published_at_str)
            if published_at > cutoff_date:
                new_state[story_id] = story_data
            else:
                cleaned_count += 1
        except (ValueError, TypeError) as e:
            # Si hay error parseando la fecha, mantener la story por seguridad
            print(f"⚠️  Error procesando story {story_id}: {str(e)}")
            new_state[story_id] = story_data
    
    scheduler.published_stories = new_state
    scheduler._save_state()
    
    print(f"✅ Limpieza completada:")
    print(f"   Stories originales: {original_count}")
    print(f"   Stories eliminadas: {cleaned_count}")
    print(f"   Stories restantes: {len(new_state)}")

def main():
    """Función principal"""
    parser = argparse.ArgumentParser(
        description='Automatización de publicaciones en Facebook e Instagram',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  python main.py run                    # Ejecutar un ciclo de publicación
  python main.py continuous             # Ejecutar continuamente (cada 60s)
  python main.py continuous -i 300      # Ejecutar cada 5 minutos
  python main.py test                   # Probar conexión con APIs
  python main.py status                 # Ver estado del sistema
  python main.py reset                  # Resetear estado
        """
    )
    
    parser.add_argument(
        'command',
        choices=['run', 'continuous', 'test', 'status', 'reset', 'clean'],
        help='Comando a ejecutar'
    )
    
    parser.add_argument(
        '-i', '--interval',
        type=int,
        default=60,
        help='Intervalo de verificación en segundos (solo para modo continuous, default: 60)'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Modo verbose (más detalles en logs)'
    )
    
    args = parser.parse_args()
    
    # Configurar logging
    setup_logging(args.verbose)
    
    # Mostrar banner
    print_banner()
    
    # Validar configuración (excepto para comando test)
    if args.command != 'test':
        if not validate_setup():
            sys.exit(1)
    
    # Ejecutar comando
    try:
        if args.command == 'run':
            run_once()
        elif args.command == 'continuous':
            run_continuous(args.interval)
        elif args.command == 'test':
            test_connection()
        elif args.command == 'status':
            show_status()
        elif args.command == 'reset':
            reset_state()
        elif args.command == 'clean':
            clean_old_state()
    except KeyboardInterrupt:
        print("\n\n👋 Aplicación detenida por el usuario")
        sys.exit(0)
    except Exception as e:
        logging.error(f"❌ Error fatal: {str(e)}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
