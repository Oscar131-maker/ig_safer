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
logger = logging.getLogger(__name__)


class FacebookStoryPublisher:
    """Publicador de Stories para Facebook"""
    
    def __init__(self, access_token: str = None):
        """
        Inicializa el publicador de Facebook
        
        Args:
            access_token: Token de acceso de Facebook (opcional, se obtiene por cuenta)
        """
        self.access_token = access_token  # Se asignará dinámicamente por cuenta
        self.graph_api_version = Config.GRAPH_API_VERSION
        self.base_url = f'https://graph.facebook.com/{self.graph_api_version}'
        self.rate_limit_wait_time = 300  # 5 minutos por defecto
    
    def publish_story(self, story_data: Dict) -> bool:
        """
        Publica una Story en Facebook usando el flujo correcto según el tipo de media
        - Imágenes: Flujo de 2 pasos con /photos y /photo_stories
        - Videos: Flujo de 3 pasos con /video_stories (upload resumible)
        
        Args:
            story_data: Diccionario con información del story
            
        Returns:
            True si se publicó exitosamente, False en caso contrario
        """
        try:
            # Obtener credenciales específicas de esta cuenta
            page_name = story_data['cuenta']
            page_id = Config.get_facebook_page_id(page_name)
            self.access_token = Config.get_facebook_access_token(page_name)
            
            media_url = story_data['media_urls'][0]  # Tomar la primera URL
            media_type = story_data['media_type']
            
            logger.info(f"📤 Publicando Story en Facebook para cuenta: {page_name}")
            logger.info(f"   Página ID: {page_id}")
            logger.info(f"   Tipo: {media_type}, URL: {media_url}")
            
            # Usar el flujo correcto según el tipo de media
            if media_type == 'IMAGE':
                return self._publish_photo_story(page_id, media_url)
            elif media_type == 'VIDEO':
                return self._publish_video_story(page_id, media_url)
            else:
                logger.error(f"   ❌ Tipo de media no soportado: {media_type}")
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
    
    def _publish_photo_story(self, page_id: str, photo_url: str) -> bool:
        """
        Publica una story de foto en Facebook (flujo de 2 pasos)
        
        Args:
            page_id: ID de la página de Facebook
            photo_url: URL de la foto
            
        Returns:
            True si se publicó exitosamente
        """
        try:
            # PASO 1: Subir la foto al endpoint /photos
            logger.info("   Paso 1/2: Subiendo foto...")
            
            # Descargar la imagen
            try:
                photo_response = requests.get(photo_url, timeout=60, verify=True)
            except requests.exceptions.SSLError as ssl_error:
                logger.warning(f"   ⚠️  Error SSL: {str(ssl_error)}")
                logger.warning("   🔄 Reintentando sin verificación SSL...")
                try:
                    photo_response = requests.get(photo_url, timeout=60, verify=False)
                except Exception as e:
                    logger.error(f"   ❌ Error descargando foto sin SSL: {str(e)}")
                    return False
            
            if photo_response.status_code != 200:
                logger.error(f"   ❌ Error descargando foto: {photo_response.status_code}")
                return False
            
            photo_content = photo_response.content
            logger.info(f"   📦 Tamaño de la foto: {len(photo_content)} bytes ({len(photo_content)/1024/1024:.2f} MB)")
            
            # Subir la foto con published=false
            upload_url = f'{self.base_url}/{page_id}/photos'
            files = {'source': ('photo.jpg', photo_content, 'image/jpeg')}
            data = {
                'access_token': self.access_token,
                'published': 'false'  # No publicar aún, solo subir
            }
            
            response_upload = requests.post(upload_url, files=files, data=data, timeout=60)
            
            # Verificar rate limits
            self._check_rate_limits(response_upload, "Paso 1 - Subir Foto")
            
            if response_upload.status_code != 200:
                logger.error(f"   ❌ Error subiendo foto: {response_upload.status_code}")
                
                # Manejar rate limit
                if self._handle_rate_limit_error(response_upload):
                    return False
                
                try:
                    error_detail = response_upload.json()
                    logger.error(f"   📄 Detalle del error: {json.dumps(error_detail, indent=2)}")
                except:
                    logger.error(f"   📄 Respuesta raw: {response_upload.text[:500]}")
                return False
            
            upload_data = response_upload.json()
            photo_id = upload_data.get('id')
            
            if not photo_id:
                logger.error("   ❌ No se recibió photo_id")
                return False
            
            logger.info(f"   ✅ Foto subida (Photo ID: {photo_id})")
            
            # PASO 2: Publicar como story usando /photo_stories
            logger.info("   Paso 2/2: Publicando como Story...")
            
            story_url = f'{self.base_url}/{page_id}/photo_stories'
            story_params = {
                'access_token': self.access_token,
                'photo_id': photo_id
            }
            
            response_story = requests.post(story_url, params=story_params, timeout=30)
            
            # Verificar rate limits
            self._check_rate_limits(response_story, "Paso 2 - Publicar Story")
            
            if response_story.status_code == 200:
                story_data = response_story.json()
                post_id = story_data.get('post_id', 'N/A')
                logger.info(f"   ✅ Story de foto publicada exitosamente en Facebook (Post ID: {post_id})")
                return True
            else:
                logger.error(f"   ❌ Error publicando story: {response_story.status_code}")
                
                # Manejar rate limit
                if self._handle_rate_limit_error(response_story):
                    return False
                
                try:
                    error_detail = response_story.json()
                    logger.error(f"   📄 Detalle del error: {json.dumps(error_detail, indent=2)}")
                except:
                    logger.error(f"   📄 Respuesta raw: {response_story.text[:500]}")
                return False
                
        except Exception as e:
            logger.error(f"   ❌ Error en publicación de foto story: {str(e)}")
            return False
    
    def _publish_video_story(self, page_id: str, video_url: str) -> bool:
        """
        Publica una story de video en Facebook (flujo de 3 pasos con upload resumible)
        Basado en: https://developers.facebook.com/docs/page-stories-api/
        
        Args:
            page_id: ID de la página de Facebook
            video_url: URL del video
            
        Returns:
            True si se publicó exitosamente
        """
        try:
            # PASO 1: Iniciar sesión de subida
            logger.info("   Paso 1/3: Iniciando sesión de subida de video...")
            endpoint_init = f'{self.base_url}/{page_id}/video_stories'
            params_init = {
                'access_token': self.access_token,
                'upload_phase': 'start'
            }
            
            response_init = requests.post(endpoint_init, params=params_init, timeout=30)
            
            # Verificar rate limits en headers
            self._check_rate_limits(response_init, "Paso 1")
            
            if response_init.status_code != 200:
                logger.error(f"   ❌ Error en paso 1: {response_init.status_code}")
                
                # Manejar rate limit
                if self._handle_rate_limit_error(response_init):
                    return False  # Rate limit detectado, abortar
                
                try:
                    error_detail = response_init.json()
                    logger.error(f"   📄 Detalle del error: {json.dumps(error_detail, indent=2)}")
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
            
            logger.info(f"   ✅ Sesión iniciada (Video ID: {video_id})")
            
            # PASO 2: Subir el archivo
            logger.info(f"   Paso 2/3: Subiendo video...")
            logger.info(f"   🔗 Video URL: {video_url}")
            
            # Intentar primero con file_url (método recomendado para URLs públicas)
            logger.info(f"   🔄 Método 1: Subida con file_url (URL pública)...")
            
            # IMPORTANTE: Según la documentación oficial, para file_url se debe incluir
            # Authorization en el header junto con file_url
            upload_headers_url = {
                'Authorization': f'OAuth {self.access_token}',
                'file_url': video_url
            }
            
            response_upload = requests.post(
                upload_url,
                headers=upload_headers_url,
                timeout=180  # Aumentar timeout para videos grandes
            )
            
            # Si file_url falla, usar subida binaria como fallback
            if response_upload.status_code != 200:
                logger.warning(f"   ⚠️  file_url falló (código {response_upload.status_code})")
                try:
                    error_data = response_upload.json()
                    logger.warning(f"   📄 Error: {json.dumps(error_data, indent=2)}")
                except:
                    logger.warning(f"   📄 Response: {response_upload.text[:200]}")
                
                logger.info(f"   🔄 Método 2: Subida binaria (descarga + upload)...")
                
                # Descargar el video localmente
                try:
                    logger.info(f"      📥 Descargando video...")
                    video_response = requests.get(video_url, timeout=120, verify=True)
                except requests.exceptions.SSLError:
                    logger.warning(f"      ⚠️  Error SSL, reintentando sin verificación...")
                    video_response = requests.get(video_url, timeout=120, verify=False)
                
                if video_response.status_code != 200:
                    logger.error(f"   ❌ Error descargando video: {video_response.status_code}")
                    return False
                
                video_content = video_response.content
                video_size = len(video_content)
                logger.info(f"      📦 Tamaño: {video_size} bytes ({video_size/1024/1024:.2f} MB)")
                
                # Validar tamaño del video (máximo 1GB para stories)
                if video_size > 1024 * 1024 * 1024:  # 1GB
                    logger.error(f"   ❌ Video demasiado grande: {video_size/1024/1024:.2f} MB (máximo 1GB)")
                    return False
                
                # Subir contenido binario
                logger.info(f"      📤 Subiendo contenido binario...")
                upload_headers_binary = {
                    'Authorization': f'OAuth {self.access_token}',
                    'offset': '0',
                    'file_size': str(video_size)
                }
                
                response_upload = requests.post(
                    upload_url,
                    headers=upload_headers_binary,
                    data=video_content,
                    timeout=300  # 5 minutos para subida binaria
                )
            
            # Verificar rate limits
            self._check_rate_limits(response_upload, "Paso 2")
            
            if response_upload.status_code != 200:
                logger.error(f"   ❌ Error en paso 2: {response_upload.status_code}")
                
                # Manejar rate limit
                if self._handle_rate_limit_error(response_upload):
                    return False
                
                try:
                    error_detail = response_upload.json()
                    logger.error(f"   📄 Detalle del error: {json.dumps(error_detail, indent=2)}")
                except:
                    logger.error(f"   📄 Respuesta raw: {response_upload.text[:500]}")
                return False
            
            logger.info(f"   ✅ Video subido exitosamente")
            self._log_response(response_upload, "Subir Archivo")
            
            # PASO 2.5: Esperar a que el video se procese (CRÍTICO)
            logger.info("   Paso 2.5: Esperando procesamiento del video...")
            if not self._wait_for_video_processing(video_id):
                logger.warning("   ⚠️  No se pudo confirmar procesamiento, intentando publicar de todos modos...")
            
            # PASO 3: Finalizar y publicar
            logger.info("   Paso 3/3: Finalizando y publicando...")
            endpoint_finish = f'{self.base_url}/{page_id}/video_stories'
            params_finish = {
                'access_token': self.access_token,
                'upload_phase': 'finish',
                'video_id': video_id,
            }
            
            response_finish = requests.post(endpoint_finish, params=params_finish, timeout=30)
            
            # Verificar rate limits
            self._check_rate_limits(response_finish, "Paso 3")
            
            if response_finish.status_code == 200:
                finish_data = response_finish.json()
                success = finish_data.get('success', False)
                post_id = finish_data.get('post_id', 'N/A')
                
                if success:
                    logger.info(f"   ✅ Story de video publicada exitosamente en Facebook (Post ID: {post_id})")
                    return True
                else:
                    logger.error(f"   ❌ La API respondió pero success=false")
                    logger.error(f"   📄 Response: {json.dumps(finish_data, indent=2)}")
                    return False
            else:
                logger.error(f"   ❌ Error en paso 3: {response_finish.status_code}")
                
                # Manejar rate limit
                if self._handle_rate_limit_error(response_finish):
                    return False
                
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
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    def _check_rate_limits(self, response: requests.Response, step_name: str):
        """
        Verifica los headers de rate limit y advierte si estamos cerca del límite
        
        Args:
            response: Respuesta HTTP
            step_name: Nombre del paso para logging
        """
        try:
            # Verificar x-app-usage (límites de aplicación)
            app_usage = response.headers.get('x-app-usage')
            if app_usage:
                usage_data = json.loads(app_usage)
                call_count = usage_data.get('call_count', 0)
                total_time = usage_data.get('total_time', 0)
                
                # Advertir si estamos cerca del límite (>80% de llamadas)
                if call_count > 80:
                    logger.warning(f"      ⚠️  [{step_name}] Rate limit alto: {call_count}% de llamadas usadas")
                    logger.warning(f"      ⏳ Aplicando delay preventivo de 60 segundos...")
                    time.sleep(60)
                elif call_count > 50:
                    logger.info(f"      ℹ️  [{step_name}] Uso de API: {call_count}% llamadas, {total_time}s tiempo")
            
            # Verificar x-business-use-case-usage (límites por página)
            business_usage = response.headers.get('x-business-use-case-usage')
            if business_usage:
                usage_data = json.loads(business_usage)
                for page_id, metrics in usage_data.items():
                    if isinstance(metrics, list) and len(metrics) > 0:
                        metric = metrics[0]
                        call_count = metric.get('call_count', 0)
                        estimated_time = metric.get('estimated_time_to_regain_access', 0)
                        
                        if estimated_time > 0:
                            logger.warning(f"      ⚠️  [{step_name}] Rate limit activo para página {page_id}")
                            logger.warning(f"      ⏳ Tiempo estimado para recuperar acceso: {estimated_time} minutos")
                            # Esperar el tiempo estimado más un buffer
                            wait_time = (estimated_time * 60) + 60
                            logger.warning(f"      ⏳ Esperando {wait_time} segundos...")
                            time.sleep(wait_time)
        except Exception as e:
            logger.debug(f"      Error verificando rate limits: {str(e)}")
    
    def _handle_rate_limit_error(self, response: requests.Response) -> bool:
        """
        Maneja errores de rate limit en la respuesta
        
        Args:
            response: Respuesta HTTP
            
        Returns:
            True si se detectó rate limit, False en caso contrario
        """
        try:
            error_data = response.json()
            error_code = error_data.get('error', {}).get('code')
            error_subcode = error_data.get('error', {}).get('error_subcode')
            error_message = error_data.get('error', {}).get('message', '')
            
            # Códigos de rate limit de Facebook
            # Code 4: Application request limit reached
            # Code 17: User request limit reached
            # Code 32: Page request limit reached
            # Code 613: Calls within one hour limit reached
            rate_limit_codes = [4, 17, 32, 613]
            
            if error_code in rate_limit_codes:
                logger.error(f"   🚫 RATE LIMIT DETECTADO (Code: {error_code})")
                logger.error(f"   📄 Mensaje: {error_message}")
                logger.warning(f"   ⏳ Esperando {self.rate_limit_wait_time} segundos antes de continuar...")
                time.sleep(self.rate_limit_wait_time)
                return True
            
            # Verificar mensaje de error por si acaso
            if 'rate limit' in error_message.lower() or 'too many calls' in error_message.lower():
                logger.error(f"   🚫 RATE LIMIT DETECTADO en mensaje de error")
                logger.error(f"   📄 Mensaje: {error_message}")
                logger.warning(f"   ⏳ Esperando {self.rate_limit_wait_time} segundos...")
                time.sleep(self.rate_limit_wait_time)
                return True
                
        except:
            pass
        
        return False
    
    def _wait_for_video_processing(self, video_id: str) -> bool:
        """
        Espera a que Facebook termine de procesar el video antes de publicarlo
        Basado en: https://developers.facebook.com/docs/page-stories-api/
        
        Args:
            video_id: ID del video subido
            
        Returns:
            True si el video está listo, False si hubo error o timeout
        """
        max_attempts = 36  # 6 minutos máximo (36 intentos x 10 segundos)
        attempt = 0
        
        check_url = f'{self.base_url}/{video_id}'
        params = {
            'access_token': self.access_token,
            'fields': 'status'
        }
        
        logger.info(f"      🔍 Verificando estado del video (ID: {video_id})...")
        
        while attempt < max_attempts:
            attempt += 1
            
            try:
                response = requests.get(check_url, params=params, timeout=30)
                
                if response.status_code != 200:
                    logger.warning(f"      ⚠️  Error verificando estado (intento {attempt}/{max_attempts}): {response.status_code}")
                    time.sleep(10)
                    continue
                
                status_data = response.json()
                status = status_data.get('status', {})
                video_status = status.get('video_status', 'unknown')
                
                # Obtener detalles de las fases
                uploading_phase = status.get('uploading_phase', {})
                processing_phase = status.get('processing_phase', {})
                publishing_phase = status.get('publishing_phase', {})
                copyright_check = status.get('copyright_check_status', {})
                
                upload_status = uploading_phase.get('status', 'unknown')
                process_status = processing_phase.get('status', 'unknown')
                copyright_status = copyright_check.get('status', 'unknown')
                
                logger.info(f"      📊 Estado (intento {attempt}/{max_attempts}):")
                logger.info(f"         video_status: {video_status}")
                logger.info(f"         uploading_phase: {upload_status}")
                logger.info(f"         processing_phase: {process_status}")
                logger.info(f"         copyright_check: {copyright_status}")
                
                # Estados posibles según documentación:
                # video_status: ready, processing, expired, error, upload_complete
                # phase status: in_progress, not_started, complete, error
                
                # Estado ideal: ready
                if video_status == 'ready':
                    logger.info(f"      ✅ Video listo para publicar (estado: ready)")
                    return True
                
                # Para Stories: upload_complete + copyright_check complete es suficiente
                # El processing_phase puede quedarse en not_started para stories
                if video_status == 'upload_complete':
                    # Si processing está complete, perfecto
                    if process_status == 'complete':
                        logger.info(f"      ✅ Video procesado completamente y listo")
                        return True
                    
                    # Si copyright check está complete y upload está complete, publicar
                    # Esto es específico para Stories donde processing puede no iniciar
                    if upload_status == 'complete' and copyright_status == 'complete':
                        logger.info(f"      ✅ Video subido y verificado, listo para publicar como story")
                        logger.info(f"         (processing_phase en not_started es normal para stories)")
                        return True
                    
                    # Si copyright aún está en progreso, esperar
                    if copyright_status == 'in_progress':
                        logger.info(f"      ⏳ Verificando copyright... esperando 10s")
                        time.sleep(10)
                    # Si processing está en progreso, esperar
                    elif process_status == 'in_progress':
                        logger.info(f"      ⏳ Procesando video... esperando 10s")
                        time.sleep(10)
                    else:
                        # Después de varios intentos con upload_complete, proceder
                        if attempt >= 3:
                            logger.info(f"      ⏳ Video subido (intento {attempt}), procediendo a publicar")
                            return True
                        else:
                            logger.info(f"      ⏳ Esperando procesamiento... 10s")
                            time.sleep(10)
                    
                elif video_status == 'error':
                    logger.error(f"      ❌ Error en procesamiento del video")
                    
                    # Mostrar detalles del error si están disponibles
                    if 'error' in processing_phase:
                        error_msg = processing_phase['error'].get('message', 'Sin mensaje')
                        logger.error(f"      📄 Error: {error_msg}")
                    
                    try:
                        logger.error(f"      📄 Status completo: {json.dumps(status, indent=2)}")
                    except:
                        pass
                    return False
                    
                elif video_status == 'expired':
                    logger.error(f"      ❌ Video expirado")
                    return False
                    
                elif video_status == 'processing':
                    # Video aún en procesamiento
                    if upload_status == 'complete' and process_status == 'in_progress':
                        logger.info(f"      ⏳ Video subido, procesando... esperando 10s")
                    elif upload_status == 'in_progress':
                        bytes_transferred = uploading_phase.get('bytes_transfered', 0)
                        logger.info(f"      ⏳ Subiendo: {bytes_transferred} bytes... esperando 10s")
                    else:
                        logger.info(f"      ⏳ Procesando... esperando 10s")
                    time.sleep(10)
                    
                else:
                    # Estado desconocido o no documentado
                    logger.warning(f"      ⚠️  Estado desconocido: {video_status}, esperando 10s...")
                    time.sleep(10)
                    
            except requests.exceptions.Timeout:
                logger.warning(f"      ⚠️  Timeout verificando estado (intento {attempt}/{max_attempts})")
                time.sleep(10)
            except Exception as e:
                logger.warning(f"      ⚠️  Error verificando estado: {str(e)}")
                time.sleep(10)
        
        logger.error(f"      ❌ Timeout esperando procesamiento del video (6 minutos)")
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
            access_token: Token de acceso (opcional, se obtiene por cuenta)
        """
        self.access_token = access_token  # Se asignará dinámicamente por cuenta
        self.graph_api_version = Config.GRAPH_API_VERSION
        self.rate_limit_wait_time = 300  # 5 minutos por defecto
    
    def publish_story(self, story_data: Dict) -> bool:
        """
        Publica una Story en Instagram usando el flujo de contenedor
        
        Args:
            story_data: Diccionario con información del story
            
        Returns:
            True si se publicó exitosamente, False en caso contrario
        """
        try:
            # Obtener credenciales específicas de esta cuenta
            username = story_data['cuenta']
            account_id = Config.get_instagram_account_id(username)
            self.access_token = Config.get_instagram_access_token(username)
            
            media_url = story_data['media_urls'][0]  # Tomar la primera URL
            media_type = story_data['media_type']
            
            logger.info(f"📤 Publicando Story en Instagram para cuenta: {username}")
            logger.info(f"   Account ID: {account_id}")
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
            
            # Verificar rate limits
            self._check_rate_limits(response_creation, "Paso 1")
            
            if response_creation.status_code != 200:
                logger.error(f"   ❌ Error creando contenedor: {response_creation.status_code}")
                
                # Manejar rate limit
                if self._handle_rate_limit_error(response_creation):
                    return False
                
                try:
                    error_detail = response_creation.json()
                    logger.error(f"   📄 Detalle del error: {json.dumps(error_detail, indent=2)}")
                except:
                    logger.error(f"   📄 Respuesta raw: {response_creation.text[:500]}")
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
            
            # Verificar rate limits
            self._check_rate_limits(response_publish, "Paso 2")
            
            if response_publish.status_code == 200:
                publish_data = response_publish.json()
                media_id = publish_data.get('id', 'N/A')
                logger.info(f"   ✅ Story publicada exitosamente en Instagram (Media ID: {media_id})")
                return True
            else:
                logger.error(f"   ❌ Error publicando: {response_publish.status_code}")
                
                # Manejar rate limit
                if self._handle_rate_limit_error(response_publish):
                    return False
                
                try:
                    error_detail = response_publish.json()
                    logger.error(f"   📄 Detalle del error: {json.dumps(error_detail, indent=2)}")
                except:
                    logger.error(f"   📄 Respuesta raw: {response_publish.text[:500]}")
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
                    logger.info(f"      Estado del video: {status_code} (intento {attempt + 1}/{max_attempts})")
                    
                    if status_code == 'FINISHED':
                        logger.info("      ✅ Video procesado correctamente")
                        return True
                    elif status_code == 'ERROR':
                        logger.error("      ❌ Error procesando video")
                        return False
                    elif status_code == 'IN_PROGRESS':
                        logger.info(f"      ⏳ Video en procesamiento, esperando {Config.VIDEO_CHECK_INTERVAL}s...")
                    
                    # Continuar esperando
                    time.sleep(Config.VIDEO_CHECK_INTERVAL)
                else:
                    logger.warning(f"      ⚠️  Error verificando estado: {status_response.status_code}")
                    
                    # Verificar rate limit en verificación de video
                    self._handle_rate_limit_error(status_response)
                    time.sleep(Config.VIDEO_CHECK_INTERVAL)
                    
            except Exception as e:
                logger.warning(f"      ⚠️  Error en verificación: {str(e)}")
                time.sleep(Config.VIDEO_CHECK_INTERVAL)
        
        logger.error("      ❌ Timeout esperando procesamiento de video")
        return False
    
    def _check_rate_limits(self, response: requests.Response, step_name: str):
        """
        Verifica los headers de rate limit y advierte si estamos cerca del límite
        
        Args:
            response: Respuesta HTTP
            step_name: Nombre del paso para logging
        """
        try:
            # Verificar x-app-usage (límites de aplicación)
            app_usage = response.headers.get('x-app-usage')
            if app_usage:
                usage_data = json.loads(app_usage)
                call_count = usage_data.get('call_count', 0)
                total_time = usage_data.get('total_time', 0)
                
                # Advertir si estamos cerca del límite (>80% de llamadas)
                if call_count > 80:
                    logger.warning(f"      ⚠️  [{step_name}] Rate limit alto: {call_count}% de llamadas usadas")
                    logger.warning(f"      ⏳ Aplicando delay preventivo de 60 segundos...")
                    time.sleep(60)
                elif call_count > 50:
                    logger.info(f"      ℹ️  [{step_name}] Uso de API: {call_count}% llamadas, {total_time}s tiempo")
            
            # Verificar x-business-use-case-usage (límites por cuenta IG)
            business_usage = response.headers.get('x-business-use-case-usage')
            if business_usage:
                usage_data = json.loads(business_usage)
                for account_id, metrics in usage_data.items():
                    if isinstance(metrics, list) and len(metrics) > 0:
                        metric = metrics[0]
                        call_count = metric.get('call_count', 0)
                        estimated_time = metric.get('estimated_time_to_regain_access', 0)
                        
                        if estimated_time > 0:
                            logger.warning(f"      ⚠️  [{step_name}] Rate limit activo para cuenta {account_id}")
                            logger.warning(f"      ⏳ Tiempo estimado para recuperar acceso: {estimated_time} minutos")
                            # Esperar el tiempo estimado más un buffer
                            wait_time = (estimated_time * 60) + 60
                            logger.warning(f"      ⏳ Esperando {wait_time} segundos...")
                            time.sleep(wait_time)
        except Exception as e:
            logger.debug(f"      Error verificando rate limits: {str(e)}")
    
    def _handle_rate_limit_error(self, response: requests.Response) -> bool:
        """
        Maneja errores de rate limit en la respuesta
        
        Args:
            response: Respuesta HTTP
            
        Returns:
            True si se detectó rate limit, False en caso contrario
        """
        try:
            error_data = response.json()
            error_code = error_data.get('error', {}).get('code')
            error_subcode = error_data.get('error', {}).get('error_subcode')
            error_message = error_data.get('error', {}).get('message', '')
            
            # Códigos de rate limit
            rate_limit_codes = [4, 17, 32, 613]
            
            if error_code in rate_limit_codes:
                logger.error(f"   🚫 RATE LIMIT DETECTADO (Code: {error_code})")
                logger.error(f"   📄 Mensaje: {error_message}")
                logger.warning(f"   ⏳ Esperando {self.rate_limit_wait_time} segundos antes de continuar...")
                time.sleep(self.rate_limit_wait_time)
                return True
            
            # Verificar mensaje de error
            if 'rate limit' in error_message.lower() or 'too many calls' in error_message.lower():
                logger.error(f"   🚫 RATE LIMIT DETECTADO en mensaje de error")
                logger.error(f"   📄 Mensaje: {error_message}")
                logger.warning(f"   ⏳ Esperando {self.rate_limit_wait_time} segundos...")
                time.sleep(self.rate_limit_wait_time)
                return True
                
        except:
            pass
        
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
