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
    
    # ============================================================================
    # CREDENCIALES POR CUENTA
    # ============================================================================
    # Cada cuenta (Facebook Page o Instagram) tiene su propio access_token e id
    # El 'name' debe coincidir EXACTAMENTE con el valor en la columna "Cuenta" del Excel
    
    # Páginas de Facebook
    # Formato: 'Nombre en Excel': {'id': 'page_id', 'access_token': 'token'}
    FACEBOOK_PAGES = {
        'Woz': {
            'id': '107882962168029',
            'access_token': 'EAAc6rRGsknUBP0vGNFeE4H9cGkGhgDtxFZBFjab1uP3BlBGq0Itix5VNuSkLBbzUwMmLVJuPKz90unA6HAjXRbENQxbE1IphK0B8UGTCIMZAoDjAgDdVs4AYxZCh2MGQE8A7erfVEcrXL7S0aLlB0ZAVQNaZBG9LAWGRI7erYLhDTpbctaugHaIvfOUvIBCNkqpot5ymRKLYhoxKzzpJdsv7C4tJcdOlpvbzFKkan1SvvHBg0wzH2FQZDZD'
        },
        'Oscar Muñoz': {
            'id': '109786584688812',
            'access_token': 'EAAc6rRGsknUBPz0k1YIpymS5pkGTvR2AOVZBTkoff3hQygAiKa5LN1WMj6pKJeyDvlgjkEjPIT5buw6vvpeze4EL76xKZBMdXkd4EKjZATHP3Feo9zHoAPna8GreXZAQkMnIFsWTEzRHtS8vNDJQ6nB3ZBTQaXtjq41LXujZCZBugYTNDeNyYuwZCladVazvgWZB1ZBQfpWG2QwRLlLumk2NdVwuzXAmiY1xJ9Oi26hgNKBSIqgscv6BnqRQZDZD'
        },
        'Seraphine': {
            'id': '103363914913483',
            'access_token': 'EAAc6rRGsknUBP0N9cnYWXCtsZCOiCBkajsCQiq9fqbNDEI6W6ZBnIbsVPOnGQnZCIIsKOBv0VTtKiMLPwBdx7gibND3GgXBxZCMEVJc7Jecn7NtWeyc1alvN5thAL1oWZCDPVg83yGRQT5AFPs4J3v09zdXhS41eEZARZAURnVKZBbSQRkOuKFYSfhf3olULUhr97WkZA5joUifg1WYNAeEwt7HyPPuF45KXYiKS8ZBqyKNEnhHPi4chbm6QZDZD'
        },
        'Vincire': {
            'id': '575851738941026',
            'access_token': 'EAAc6rRGsknUBP2uM4ZCbH4z1v6cXweRjqk5zsyZBBwMRqZAodhE2rQlO0RwzIGdIpx3Hx21ZBsyfHSJfdTsCpPr2ANz61hI95h0Th4WgBv8VR4MNAFAPF15nobbY2cMI90xbh37RcWNM76ftLe03rCYLZAdlOGlANmk1cAQSELceMW8IkWW4v2MVTGUBqNFEddO7rTSrFPxbJsGlmV7VtaZCD2z9N96OJdQfdNCg3mRTVaCyeKsDfRtf0ZD'
        },
        # Agrega más páginas aquí según necesites
    }
    
    # Cuentas de Instagram
    # Formato: 'username': {'id': 'instagram_account_id', 'access_token': 'token'}
    INSTAGRAM_ACCOUNTS = {
        'oscar.webmaster': {
            'id': '17841457406429883',
            'access_token': 'EAAc6rRGsknUBPz0k1YIpymS5pkGTvR2AOVZBTkoff3hQygAiKa5LN1WMj6pKJeyDvlgjkEjPIT5buw6vvpeze4EL76xKZBMdXkd4EKjZATHP3Feo9zHoAPna8GreXZAQkMnIFsWTEzRHtS8vNDJQ6nB3ZBTQaXtjq41LXujZCZBugYTNDeNyYuwZCladVazvgWZB1ZBQfpWG2QwRLlLumk2NdVwuzXAmiY1xJ9Oi26hgNKBSIqgscv6BnqRQZDZD'
        },
        'vincire.agency': {
            'id': '17841472581955482',
            'access_token': 'EAAc6rRGsknUBP2uM4ZCbH4z1v6cXweRjqk5zsyZBBwMRqZAodhE2rQlO0RwzIGdIpx3Hx21ZBsyfHSJfdTsCpPr2ANz61hI95h0Th4WgBv8VR4MNAFAPF15nobbY2cMI90xbh37RcWNM76ftLe03rCYLZAdlOGlANmk1cAQSELceMW8IkWW4v2MVTGUBqNFEddO7rTSrFPxbJsGlmV7VtaZCD2z9N96OJdQfdNCg3mRTVaCyeKsDfRtf0ZD'
        },
        # Agrega más cuentas de Instagram aquí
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
    def get_facebook_page_id(cls, page_name: str) -> str:
        """Obtiene el ID de página de Facebook por nombre"""
        page_data = cls.FACEBOOK_PAGES.get(page_name)
        if not page_data:
            raise ValueError(f"No se encontró configuración de página de Facebook para: {page_name}")
        return page_data['id']
    
    @classmethod
    def get_facebook_access_token(cls, page_name: str) -> str:
        """Obtiene el access token de una página de Facebook por nombre"""
        page_data = cls.FACEBOOK_PAGES.get(page_name)
        if not page_data:
            raise ValueError(f"No se encontró configuración de página de Facebook para: {page_name}")
        return page_data['access_token']
    
    @classmethod
    def get_instagram_account_id(cls, username: str) -> str:
        """Obtiene el ID de cuenta de Instagram por username"""
        account_data = cls.INSTAGRAM_ACCOUNTS.get(username)
        if not account_data:
            raise ValueError(f"No se encontró configuración de cuenta de Instagram para: {username}")
        return account_data['id']
    
    @classmethod
    def get_instagram_access_token(cls, username: str) -> str:
        """Obtiene el access token de una cuenta de Instagram por username"""
        account_data = cls.INSTAGRAM_ACCOUNTS.get(username)
        if not account_data:
            raise ValueError(f"No se encontró configuración de cuenta de Instagram para: {username}")
        return account_data['access_token']
    
    @classmethod
    def validate_config(cls) -> bool:
        """Valida que la configuración esté completa"""
        # Validar que haya al menos una página o cuenta configurada
        if not cls.FACEBOOK_PAGES and not cls.INSTAGRAM_ACCOUNTS:
            print("⚠️  ADVERTENCIA: No hay páginas de Facebook ni cuentas de Instagram configuradas")
            return False
        
        # Validar que cada cuenta tenga id y access_token
        for page_name, page_data in cls.FACEBOOK_PAGES.items():
            if not isinstance(page_data, dict):
                print(f"⚠️  ADVERTENCIA: Configuración inválida para página '{page_name}'")
                return False
            if not page_data.get('id') or not page_data.get('access_token'):
                print(f"⚠️  ADVERTENCIA: Falta 'id' o 'access_token' para página '{page_name}'")
                return False
            if len(page_data['access_token']) < 50:
                print(f"⚠️  ADVERTENCIA: Token inválido para página '{page_name}'")
                return False
        
        for username, account_data in cls.INSTAGRAM_ACCOUNTS.items():
            if not isinstance(account_data, dict):
                print(f"⚠️  ADVERTENCIA: Configuración inválida para cuenta IG '{username}'")
                return False
            if not account_data.get('id') or not account_data.get('access_token'):
                print(f"⚠️  ADVERTENCIA: Falta 'id' o 'access_token' para cuenta IG '{username}'")
                return False
            if len(account_data['access_token']) < 50:
                print(f"⚠️  ADVERTENCIA: Token inválido para cuenta IG '{username}'")
                return False
        
        # Crear directorios necesarios
        os.makedirs(cls.LOG_DIR, exist_ok=True)
        os.makedirs(cls.FB_DATA_DIR, exist_ok=True)
        os.makedirs(cls.IG_DATA_DIR, exist_ok=True)
        
        return True
