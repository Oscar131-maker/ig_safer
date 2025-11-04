"""
Módulo de publicadores para Facebook e Instagram Stories.
Basado en los scripts funcionales existentes, adaptado para automatización.
Compatible con Graph API v24.0
"""

import requests
import time
import json
from typing import Dict, Optional
from config import Config
import logging

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FacebookStoryPublisher:
    """Publicador de Stories para Facebook"""
    
    def __init__(self, access_token: str = None):
        """
        Inicializa el publicador de Facebook
        
        Args:
            access_token: Token de acceso de Facebook (opcional, usa config por defecto)
        """
        self.access_token = access_token or Config.FACEBOOK_ACCESS_TOKEN
        self.graph_api_version = Config.GRAPH_API_VERSION
        self.base_url = f'https://graph.facebook.com/{self.graph_api_version}'
    
    def publish_story(self, story_data: Dict) -> bool:
        """
        Publica una Story en Facebook usando el flujo de 3 pasos
        
        Args:
            story_data: Diccionario con información del story
            
        Returns:
            True si se publicó exitosamente, False en caso contrario
        """
        try:
            page_id = Config.get_facebook_page_id(story_data['cuenta'])
            media_url = story_data['media_urls'][0]  # Tomar la primera URL
            
            logger.info(f"📤 Publicando Story en Facebook para cuenta: {story_data['cuenta']}")
            logger.info(f"   Tipo: {story_data['media_type']}, URL: {media_url}")
            
            # PASO 1: Iniciar sesión de subida
            logger.info("   Paso 1/3: Iniciando sesión de subida...")
            endpoint_init = f'{self.base_url}/{page_id}/video_stories'
            params_init = {
                'access_token': self.access_token,
                'upload_phase': 'start'
            }
            
            response_init = requests.post(endpoint_init, params=params_init, timeout=30)
            
            if response_init.status_code != 200:
                logger.error(f"   ❌ Error en paso 1: {response_init.status_code}")
                try:
                    error_detail = response_init.json()
                    logger.error(f"   📄 Detalle del error: {json.dumps(error_detail, indent=2)}")
                    
                    # Detectar rate limit
                    if error_detail.get('error', {}).get('code') == 4:
                        logger.warning("   ⏳ Rate limit alcanzado. Esperando 5 minutos...")
                        time.sleep(300)  # Esperar 5 minutos
                except:
                    logger.error(f"   📄 Respuesta raw: {response_init.text[:500]}")
                return False
            
            self._log_response(response_init, "Iniciar Sesión")
            
            init_data = response_init.json()
            upload_url = init_data.get('upload_url')
            video_id = init_data.get('video_id')
            
            if not upload_url or not video_id:
                logger.error("   ❌ No se recibió upload_url o video_id")
                return False
            
            # PASO 2: Subir el archivo
            logger.info(f"   Paso 2/3: Subiendo archivo (ID: {video_id})...")
            
            # Descargar el contenido del media (con SSL verification deshabilitado si falla)
            try:
                media_response = requests.get(media_url, timeout=60, verify=True)
            except requests.exceptions.SSLError:
                logger.warning("   ⚠️  Error SSL, reintentando sin verificación...")
                media_response = requests.get(media_url, timeout=60, verify=False)
            
            if media_response.status_code != 200:
                logger.error(f"   ❌ Error descargando media: {media_response.status_code}")
                return False
            
            media_content = media_response.content
            logger.info(f"   📦 Tamaño del archivo: {len(media_content)} bytes ({len(media_content)/1024/1024:.2f} MB)")
            logger.info(f"   🔗 Upload URL: {upload_url[:100]}...")
            
            # Subir el contenido
            upload_headers = {
                'Authorization': f'OAuth {self.access_token}',
                'offset': '0',
                'file_size': str(len(media_content))
            }
            
            response_upload = requests.post(
                upload_url,
                headers=upload_headers,
                data=media_content,
                timeout=300
            )
            
            if response_upload.status_code != 200:
                logger.error(f"   ❌ Error en paso 2: {response_upload.status_code}")
                try:
                    error_detail = response_upload.json()
                    logger.error(f"   📄 Detalle del error: {json.dumps(error_detail, indent=2)}")
                except:
                    logger.error(f"   📄 Respuesta raw: {response_upload.text[:500]}")
                return False
            
            self._log_response(response_upload, "Subir Archivo")
            
            # PASO 3: Finalizar y publicar
            logger.info("   Paso 3/3: Finalizando y publicando...")
            endpoint_finish = f'{self.base_url}/{page_id}/video_stories'
            params_finish = {
                'access_token': self.access_token,
                'upload_phase': 'finish',
                'video_id': video_id,
            }
            
            response_finish = requests.post(endpoint_finish, params=params_finish, timeout=30)
            
            if response_finish.status_code == 200:
                logger.info("   ✅ Story publicada exitosamente en Facebook")
                return True
            else:
                logger.error(f"   ❌ Error en paso 3: {response_finish.status_code}")
                try:
                    error_detail = response_finish.json()
                    logger.error(f"   📄 Detalle del error: {json.dumps(error_detail, indent=2)}")
                except:
                    logger.error(f"   📄 Respuesta raw: {response_finish.text[:500]}")
                return False
            
        except requests.exceptions.Timeout:
            logger.error("   ❌ Timeout en la petición a Facebook API")
            return False
        except requests.exceptions.RequestException as e:
            logger.error(f"   ❌ Error de red: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"   ❌ Error inesperado: {str(e)}")
            return False
    
    def _log_response(self, response: requests.Response, step_name: str):
        """Log de respuesta de API"""
        logger.debug(f"      [{step_name}] Status: {response.status_code}")
        try:
            logger.debug(f"      Response: {json.dumps(response.json(), indent=2)}")
        except:
            logger.debug(f"      Response Text: {response.text[:200]}")


class InstagramStoryPublisher:
    """Publicador de Stories para Instagram"""
    
    def __init__(self, access_token: str = None):
        """
        Inicializa el publicador de Instagram
        
        Args:
            access_token: Token de acceso (opcional, usa config por defecto)
        """
        self.access_token = access_token or Config.FACEBOOK_ACCESS_TOKEN
        self.graph_api_version = Config.GRAPH_API_VERSION
    
    def publish_story(self, story_data: Dict) -> bool:
        """
        Publica una Story en Instagram usando el flujo de contenedor
        
        Args:
            story_data: Diccionario con información del story
            
        Returns:
            True si se publicó exitosamente, False en caso contrario
        """
        try:
            account_id = Config.get_instagram_account_id(story_data['cuenta'])
            media_url = story_data['media_urls'][0]  # Tomar la primera URL
            media_type = story_data['media_type']
            
            logger.info(f"📤 Publicando Story en Instagram para cuenta: {story_data['cuenta']}")
            logger.info(f"   Tipo: {media_type}, URL: {media_url}")
            
            base_url = f'https://graph.facebook.com/{self.graph_api_version}/{account_id}'
            
            # PASO 1: Crear contenedor de media
            logger.info("   Paso 1/2: Creando contenedor de Story...")
            media_creation_url = f'{base_url}/media'
            
            creation_params = {
                'access_token': self.access_token,
                'media_type': 'STORIES'
            }
            
            if media_type == 'IMAGE':
                creation_params['image_url'] = media_url
            elif media_type == 'VIDEO':
                creation_params['video_url'] = media_url
            else:
                logger.error(f"   ❌ Tipo de media no soportado: {media_type}")
                return False
            
            response_creation = requests.post(
                media_creation_url,
                params=creation_params,
                timeout=30
            )
            self._log_response(response_creation, "Creación de Contenedor")
            
            if response_creation.status_code != 200:
                logger.error(f"   ❌ Error creando contenedor: {response_creation.status_code}")
                return False
            
            creation_id = response_creation.json().get('id')
            
            if not creation_id:
                logger.error("   ❌ No se recibió creation_id")
                return False
            
            # PASO 1.5: Si es video, verificar estado
            if media_type == 'VIDEO':
                logger.info("   Paso 1.5: Verificando procesamiento de video...")
                if not self._wait_for_video_processing(creation_id):
                    logger.error("   ❌ Error en procesamiento de video")
                    return False
            
            # PASO 2: Publicar el contenedor
            logger.info("   Paso 2/2: Publicando contenedor...")
            media_publish_url = f'{base_url}/media_publish'
            publish_params = {
                'access_token': self.access_token,
                'creation_id': creation_id
            }
            
            response_publish = requests.post(
                media_publish_url,
                params=publish_params,
                timeout=30
            )
            self._log_response(response_publish, "Publicación")
            
            if response_publish.status_code == 200:
                logger.info("   ✅ Story publicada exitosamente en Instagram")
                return True
            else:
                logger.error(f"   ❌ Error publicando: {response_publish.status_code}")
                return False
            
        except requests.exceptions.Timeout:
            logger.error("   ❌ Timeout en la petición a Instagram API")
            return False
        except requests.exceptions.RequestException as e:
            logger.error(f"   ❌ Error de red: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"   ❌ Error inesperado: {str(e)}")
            return False
    
    def _wait_for_video_processing(self, creation_id: str) -> bool:
        """
        Espera a que el video termine de procesarse
        
        Args:
            creation_id: ID del contenedor de media
            
        Returns:
            True si el video se procesó correctamente
        """
        status_url = f'https://graph.facebook.com/{self.graph_api_version}/{creation_id}'
        status_params = {
            'fields': 'status_code',
            'access_token': self.access_token
        }
        
        max_attempts = Config.VIDEO_MAX_WAIT_TIME // Config.VIDEO_CHECK_INTERVAL
        
        for attempt in range(max_attempts):
            try:
                status_response = requests.get(status_url, params=status_params, timeout=10)
                
                if status_response.status_code == 200:
                    status_code = status_response.json().get('status_code')
                    logger.info(f"      Estado del video: {status_code}")
                    
                    if status_code == 'FINISHED':
                        logger.info("      ✅ Video procesado correctamente")
                        return True
                    elif status_code == 'ERROR':
                        logger.error("      ❌ Error procesando video")
                        return False
                    
                    # Continuar esperando
                    time.sleep(Config.VIDEO_CHECK_INTERVAL)
                else:
                    logger.warning(f"      ⚠️  Error verificando estado: {status_response.status_code}")
                    time.sleep(Config.VIDEO_CHECK_INTERVAL)
                    
            except Exception as e:
                logger.warning(f"      ⚠️  Error en verificación: {str(e)}")
                time.sleep(Config.VIDEO_CHECK_INTERVAL)
        
        logger.error("      ❌ Timeout esperando procesamiento de video")
        return False
    
    def _log_response(self, response: requests.Response, step_name: str):
        """Log de respuesta de API"""
        logger.debug(f"      [{step_name}] Status: {response.status_code}")
        try:
            logger.debug(f"      Response: {json.dumps(response.json(), indent=2)}")
        except:
            logger.debug(f"      Response Text: {response.text[:200]}")


class PublisherFactory:
    """Factory para crear publicadores según la plataforma"""
    
    @staticmethod
    def get_publisher(platform: str):
        """
        Obtiene el publicador apropiado para la plataforma
        
        Args:
            platform: 'facebook' o 'instagram'
            
        Returns:
            Instancia del publicador correspondiente
        """
        if platform.lower() == 'facebook':
            return FacebookStoryPublisher()
        elif platform.lower() == 'instagram':
            return InstagramStoryPublisher()
        else:
            raise ValueError(f"Plataforma no soportada: {platform}")
