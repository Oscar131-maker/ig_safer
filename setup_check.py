"""
Script de verificación de configuración inicial.
Ejecuta este script para verificar que todo está correctamente configurado.
"""

import sys
import os
from pathlib import Path

def print_header(text):
    """Imprime un encabezado"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)

def print_check(passed, message):
    """Imprime resultado de verificación"""
    icon = "✅" if passed else "❌"
    print(f"{icon} {message}")
    return passed

def check_python_version():
    """Verifica la versión de Python"""
    print_header("1. Verificando Python")
    version = sys.version_info
    passed = version.major == 3 and version.minor >= 8
    print_check(passed, f"Python {version.major}.{version.minor}.{version.micro}")
    if not passed:
        print("   ⚠️  Se requiere Python 3.8 o superior")
    return passed

def check_dependencies():
    """Verifica las dependencias"""
    print_header("2. Verificando Dependencias")
    
    dependencies = {
        'requests': 'requests',
        'pandas': 'pandas',
        'openpyxl': 'openpyxl',
        'pytz': 'pytz',
    }
    
    all_ok = True
    for name, import_name in dependencies.items():
        try:
            __import__(import_name)
            print_check(True, f"{name} instalado")
        except ImportError:
            print_check(False, f"{name} NO instalado")
            all_ok = False
    
    if not all_ok:
        print("\n   💡 Ejecuta: pip install -r requirements.txt")
    
    return all_ok

def check_config():
    """Verifica la configuración"""
    print_header("3. Verificando Configuración")
    
    try:
        from config import Config
        
        # Verificar token
        token_ok = Config.FACEBOOK_ACCESS_TOKEN != 'TU_TOKEN_AQUI'
        print_check(token_ok, "Token de acceso configurado" if token_ok else "Token NO configurado")
        
        # Verificar páginas de Facebook
        fb_pages_ok = len(Config.FACEBOOK_PAGES) > 0
        print_check(fb_pages_ok, f"Páginas de Facebook: {len(Config.FACEBOOK_PAGES)}")
        if fb_pages_ok:
            for username in Config.FACEBOOK_PAGES:
                print(f"      - {username}")
        
        # Verificar cuentas de Instagram
        ig_accounts_ok = len(Config.INSTAGRAM_ACCOUNTS) > 0
        print_check(ig_accounts_ok, f"Cuentas de Instagram: {len(Config.INSTAGRAM_ACCOUNTS)}")
        if ig_accounts_ok:
            for username in Config.INSTAGRAM_ACCOUNTS:
                print(f"      - {username}")
        
        # Verificar versión de API
        api_ok = Config.GRAPH_API_VERSION == 'v24.0'
        print_check(api_ok, f"Graph API: {Config.GRAPH_API_VERSION}")
        
        return token_ok and fb_pages_ok and ig_accounts_ok and api_ok
        
    except Exception as e:
        print_check(False, f"Error cargando config: {str(e)}")
        return False

def check_directories():
    """Verifica los directorios necesarios"""
    print_header("4. Verificando Estructura de Directorios")
    
    from config import Config
    
    dirs = {
        'Datos': Config.DATA_DIR,
        'Facebook': Config.FB_DATA_DIR,
        'Instagram': Config.IG_DATA_DIR,
        'Logs': Config.LOG_DIR,
    }
    
    all_ok = True
    for name, path in dirs.items():
        exists = Path(path).exists()
        print_check(exists, f"Directorio {name}: {path}")
        if not exists:
            all_ok = False
    
    if not all_ok:
        print("\n   💡 Los directorios se crearán automáticamente al ejecutar")
    
    return True  # No es crítico

def check_excel_files():
    """Verifica archivos Excel"""
    print_header("5. Verificando Archivos Excel")
    
    from config import Config
    
    fb_files = list(Path(Config.FB_DATA_DIR).glob('*.xlsx'))
    ig_files = list(Path(Config.IG_DATA_DIR).glob('*.xlsx'))
    
    print_check(len(fb_files) > 0, f"Archivos Facebook: {len(fb_files)}")
    for f in fb_files:
        print(f"      - {f.name}")
    
    print_check(len(ig_files) > 0, f"Archivos Instagram: {len(ig_files)}")
    for f in ig_files:
        print(f"      - {f.name}")
    
    has_files = len(fb_files) > 0 or len(ig_files) > 0
    
    if not has_files:
        print("\n   💡 Crea archivos Excel en data/fb/ o data/ig/")
        print("   📖 Consulta EJEMPLO_EXCEL.md para ver la estructura")
    
    return has_files

def check_api_connection():
    """Verifica conexión con API"""
    print_header("6. Verificando Conexión con API")
    
    try:
        import requests
        from config import Config
        
        if Config.FACEBOOK_ACCESS_TOKEN == 'TU_TOKEN_AQUI':
            print_check(False, "Configura el token primero")
            return False
        
        url = f"https://graph.facebook.com/{Config.GRAPH_API_VERSION}/me"
        params = {'access_token': Config.FACEBOOK_ACCESS_TOKEN}
        
        print("   🔌 Conectando con Facebook Graph API...")
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print_check(True, f"Conectado como: {data.get('name', 'N/A')}")
            print(f"      ID: {data.get('id', 'N/A')}")
            return True
        else:
            print_check(False, f"Error de conexión: {response.status_code}")
            print(f"      {response.text[:200]}")
            return False
            
    except Exception as e:
        print_check(False, f"Error: {str(e)}")
        return False

def main():
    """Función principal"""
    print("""
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║   🔍 VERIFICACIÓN DE CONFIGURACIÓN                            ║
║   Sistema de Automatización de Publicaciones                 ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
    """)
    
    checks = [
        ("Python", check_python_version),
        ("Dependencias", check_dependencies),
        ("Configuración", check_config),
        ("Directorios", check_directories),
        ("Archivos Excel", check_excel_files),
        ("API", check_api_connection),
    ]
    
    results = {}
    for name, check_func in checks:
        try:
            results[name] = check_func()
        except Exception as e:
            print(f"\n❌ Error en verificación de {name}: {str(e)}")
            results[name] = False
    
    # Resumen
    print_header("📊 RESUMEN")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for name, result in results.items():
        icon = "✅" if result else "❌"
        print(f"{icon} {name}")
    
    print(f"\n📈 Resultado: {passed}/{total} verificaciones pasadas")
    
    if passed == total:
        print("\n🎉 ¡Todo está configurado correctamente!")
        print("\n🚀 Próximos pasos:")
        print("   1. Crea tus archivos Excel con contenido")
        print("   2. Ejecuta: python main.py status")
        print("   3. Ejecuta: python main.py continuous")
    else:
        print("\n⚠️  Hay problemas que resolver:")
        print("\n📖 Consulta los siguientes recursos:")
        print("   - README.md: Documentación completa")
        print("   - GUIA_RAPIDA.md: Guía de inicio rápido")
        print("   - EJEMPLO_EXCEL.md: Ejemplos de archivos Excel")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()
