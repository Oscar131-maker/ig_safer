"""
Configuración centralizada para la aplicación de automatización de publicaciones.
Actualizado para Graph API v24.0 (Noviembre 2025)
"""

import os
from typing import Dict

class Config:
    """Clase de configuración para credenciales y parámetros de API"""
    
    # Versión de Graph API
    GRAPH_API_VERSION = 'v24.0'
    
    # Credenciales de Facebook/Instagram
    # IMPORTANTE: En producción, usa variables de entorno o un archivo .env
    FACEBOOK_ACCESS_TOKEN = os.getenv('FB_ACCESS_TOKEN', 'EAAc6rRGsknUBPz0k1YIpymS5pkGTvR2AOVZBTkoff3hQygAiKa5LN1WMj6pKJeyDvlgjkEjPIT5buw6vvpeze4EL76xKZBMdXkd4EKjZATHP3Feo9zHoAPna8GreXZAQkMnIFsWTEzRHtS8vNDJQ6nB3ZBTQaXtjq41LXujZCZBugYTNDeNyYuwZCladVazvgWZB1ZBQfpWG2QwRLlLumk2NdVwuzXAmiY1xJ9Oi26hgNKBSIqgscv6BnqRQZDZD')
    
    # IDs de cuentas (formato: {username: id})
    FACEBOOK_PAGES = {
        'Oscar Muñoz': '109786584688812',  # Ejemplo - actualiza con tus IDs reales
    }
    
    INSTAGRAM_ACCOUNTS = {
        'oscar.webmaster': '17841457406429883',  # Ejemplo - actualiza con tus IDs reales
    }
    
    # ============================================================================
    # ARCHIVOS EXCEL A PROCESAR
    # ============================================================================
    # Aquí defines explícitamente qué archivos Excel quieres procesar
    # Puedes usar rutas absolutas o relativas al directorio del proyecto
    
    # Archivos Excel para FACEBOOK
    FACEBOOK_EXCEL_FILES = [
        'data/fb/stories_oscarwebmaster_nov_fb.xlsx',
        # 'data/fb/stories_oscarwebmaster_dic_fb.xlsx',  # Descomenta para activar
        # 'data/fb/otro_archivo_fb.xlsx',
    ]
    
    # Archivos Excel para INSTAGRAM
    INSTAGRAM_EXCEL_FILES = [
        'data/ig/stories_oscarwebmaster_nov_ig.xlsx',
        # 'data/ig/stories_oscarwebmaster_dic_ig.xlsx',  # Descomenta para activar
        # 'data/ig/otro_archivo_ig.xlsx',
    ]
    
    # ============================================================================
    
    # Rutas de archivos
    DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
    FB_DATA_DIR = os.path.join(DATA_DIR, 'fb')
    IG_DATA_DIR = os.path.join(DATA_DIR, 'ig')
    
    # Configuración de zona horaria (Nicaragua)
    TIMEZONE = 'America/Managua'
    
    # Configuración de reintentos
    MAX_RETRIES = 3
    RETRY_DELAY = 5  # segundos
    
    # Configuración de logs
    # En Railway, usar volumen persistente si está disponible
    VOLUME_PATH = os.getenv('RAILWAY_VOLUME_MOUNT_PATH', '')
    if VOLUME_PATH:
        LOG_DIR = os.path.join(VOLUME_PATH, 'logs')
    else:
        LOG_DIR = os.path.join(os.path.dirname(__file__), 'logs')
    LOG_FILE = os.path.join(LOG_DIR, 'automation.log')
    
    # Tiempo de espera entre publicaciones (segundos)
    DELAY_BETWEEN_POSTS = 15
    
    # Tiempo de espera para verificación de videos (segundos)
    VIDEO_CHECK_INTERVAL = 10
    VIDEO_MAX_WAIT_TIME = 300  # 5 minutos máximo
    
    @classmethod
    def get_facebook_page_id(cls, username: str) -> str:
        """Obtiene el ID de página de Facebook por username"""
        page_id = cls.FACEBOOK_PAGES.get(username)
        if not page_id:
            raise ValueError(f"No se encontró ID de página de Facebook para el usuario: {username}")
        return page_id
    
    @classmethod
    def get_instagram_account_id(cls, username: str) -> str:
        """Obtiene el ID de cuenta de Instagram por username"""
        account_id = cls.INSTAGRAM_ACCOUNTS.get(username)
        if not account_id:
            raise ValueError(f"No se encontró ID de cuenta de Instagram para el usuario: {username}")
        return account_id
    
    @classmethod
    def validate_config(cls) -> bool:
        """Valida que la configuración esté completa"""
        # Validar que el token no esté vacío y tenga una longitud mínima
        if not cls.FACEBOOK_ACCESS_TOKEN or len(cls.FACEBOOK_ACCESS_TOKEN) < 50:
            print("⚠️  ADVERTENCIA: Token de acceso no configurado o inválido")
            return False
        
        # Validar que haya al menos una página o cuenta configurada
        if not cls.FACEBOOK_PAGES and not cls.INSTAGRAM_ACCOUNTS:
            print("⚠️  ADVERTENCIA: No hay páginas de Facebook ni cuentas de Instagram configuradas")
            return False
        
        # Crear directorios necesarios
        os.makedirs(cls.LOG_DIR, exist_ok=True)
        os.makedirs(cls.FB_DATA_DIR, exist_ok=True)
        os.makedirs(cls.IG_DATA_DIR, exist_ok=True)
        
        return True
