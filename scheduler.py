"""
Módulo de programación y gestión de publicaciones automáticas.
"""

import time
from datetime import datetime, timedelta
from typing import List, Dict
import logging
from pathlib import Path
import json
import pytz

from config import Config
from excel_reader import ExcelReader
from publishers import PublisherFactory

logger = logging.getLogger(__name__)


class ContentScheduler:
    """Gestor de programación de contenido"""
    
    def __init__(self):
        """Inicializa el scheduler"""
        self.excel_reader = ExcelReader()
        self.timezone = pytz.timezone(Config.TIMEZONE)
        self.state_file = Path(Config.LOG_DIR) / 'scheduler_state.json'
        self.published_stories = self._load_state()
    
    def load_all_stories(self) -> Dict[str, List[Dict]]:
        """
        Carga todos los archivos Excel de stories definidos en Config
        
        Returns:
            Diccionario con stories de Facebook e Instagram
        """
        stories = {
            'facebook': [],
            'instagram': []
        }
        
        base_dir = Path(__file__).parent
        
        # Cargar archivos de Facebook definidos en Config
        logger.info(f"📂 Archivos Facebook configurados: {len(Config.FACEBOOK_EXCEL_FILES)}")
        for file_path in Config.FACEBOOK_EXCEL_FILES:
            try:
                # Convertir a ruta absoluta si es relativa
                full_path = base_dir / file_path if not Path(file_path).is_absolute() else Path(file_path)
                
                if not full_path.exists():
                    logger.warning(f"   ⚠️  Archivo no encontrado: {file_path}")
                    continue
                
                logger.info(f"   📄 Cargando: {full_path.name}")
                fb_stories = self.excel_reader.read_stories_file(str(full_path), 'facebook')
                stories['facebook'].extend(fb_stories)
                logger.info(f"      ✅ {len(fb_stories)} stories cargadas")
            except Exception as e:
                logger.error(f"      ❌ Error: {str(e)}")
        
        # Cargar archivos de Instagram definidos en Config
        logger.info(f"📂 Archivos Instagram configurados: {len(Config.INSTAGRAM_EXCEL_FILES)}")
        for file_path in Config.INSTAGRAM_EXCEL_FILES:
            try:
                # Convertir a ruta absoluta si es relativa
                full_path = base_dir / file_path if not Path(file_path).is_absolute() else Path(file_path)
                
                if not full_path.exists():
                    logger.warning(f"   ⚠️  Archivo no encontrado: {file_path}")
                    continue
                
                logger.info(f"   📄 Cargando: {full_path.name}")
                ig_stories = self.excel_reader.read_stories_file(str(full_path), 'instagram')
                stories['instagram'].extend(ig_stories)
                logger.info(f"      ✅ {len(ig_stories)} stories cargadas")
            except Exception as e:
                logger.error(f"      ❌ Error: {str(e)}")
        
        total = len(stories['facebook']) + len(stories['instagram'])
        logger.info(f"📊 Total de stories cargadas: {total}")
        
        return stories
    
    def get_pending_stories(self, all_stories: Dict[str, List[Dict]]) -> List[Dict]:
        """
        Obtiene las stories que deben publicarse ahora
        
        Args:
            all_stories: Diccionario con todas las stories
            
        Returns:
            Lista de stories pendientes de publicación
        """
        current_time = datetime.now(self.timezone)
        pending = []
        
        for platform, stories in all_stories.items():
            for story in stories:
                # Verificar si ya fue publicada
                story_id = self._get_story_id(story)
                if story_id in self.published_stories:
                    continue
                
                # Verificar si debe publicarse ahora
                scheduled_time = story['scheduled_datetime']
                if scheduled_time <= current_time:
                    pending.append(story)
        
        # Ordenar por fecha programada (más antiguas primero)
        pending.sort(key=lambda x: x['scheduled_datetime'])
        
        return pending
    
    def publish_story(self, story: Dict) -> bool:
        """
        Publica una story individual
        
        Args:
            story: Diccionario con información de la story
            
        Returns:
            True si se publicó exitosamente
        """
        try:
            # Obtener el publicador apropiado
            publisher = PublisherFactory.get_publisher(story['platform'])
            
            # Intentar publicar con reintentos
            max_retries = Config.MAX_RETRIES
            for attempt in range(max_retries):
                if attempt > 0:
                    logger.info(f"   🔄 Reintento {attempt + 1}/{max_retries}")
                    time.sleep(Config.RETRY_DELAY)
                
                success = publisher.publish_story(story)
                
                if success:
                    # Marcar como publicada
                    story_id = self._get_story_id(story)
                    self.published_stories[story_id] = {
                        'published_at': datetime.now(self.timezone).isoformat(),
                        'platform': story['platform'],
                        'cuenta': story['cuenta']
                    }
                    self._save_state()
                    return True
            
            # Si llegamos aquí, todos los intentos fallaron
            logger.error(f"   ❌ Falló después de {max_retries} intentos")
            return False
            
        except Exception as e:
            logger.error(f"   ❌ Error publicando story: {str(e)}")
            return False
    
    def run_once(self):
        """Ejecuta un ciclo de publicación"""
        logger.info("=" * 60)
        logger.info("🚀 Iniciando ciclo de publicación")
        logger.info(f"⏰ Hora actual: {datetime.now(self.timezone).strftime('%d/%m/%Y %H:%M:%S')}")
        logger.info("=" * 60)
        
        try:
            # Cargar todas las stories
            all_stories = self.load_all_stories()
            
            # Obtener stories pendientes
            pending = self.get_pending_stories(all_stories)
            
            if not pending:
                logger.info("✅ No hay stories pendientes de publicación")
                return
            
            logger.info(f"📋 Stories pendientes: {len(pending)}")
            
            # Publicar cada story
            success_count = 0
            failed_count = 0
            
            for i, story in enumerate(pending, 1):
                logger.info(f"\n{'─' * 60}")
                logger.info(f"📝 Story {i}/{len(pending)}")
                logger.info(f"   Plataforma: {story['platform'].upper()}")
                logger.info(f"   Cuenta: {story['cuenta']}")
                logger.info(f"   Programada: {story['scheduled_datetime'].strftime('%d/%m/%Y %H:%M')}")
                logger.info(f"{'─' * 60}")
                
                success = self.publish_story(story)
                
                if success:
                    success_count += 1
                    logger.info(f"✅ Story {i} publicada exitosamente")
                else:
                    failed_count += 1
                    logger.error(f"❌ Story {i} falló")
                
                # Esperar entre publicaciones (excepto en la última)
                if i < len(pending):
                    logger.info(f"⏳ Esperando {Config.DELAY_BETWEEN_POSTS} segundos...")
                    time.sleep(Config.DELAY_BETWEEN_POSTS)
            
            # Resumen
            logger.info("\n" + "=" * 60)
            logger.info("📊 RESUMEN DEL CICLO")
            logger.info(f"   ✅ Exitosas: {success_count}")
            logger.info(f"   ❌ Fallidas: {failed_count}")
            logger.info(f"   📝 Total: {len(pending)}")
            logger.info("=" * 60)
            
        except Exception as e:
            logger.error(f"❌ Error en ciclo de publicación: {str(e)}")
    
    def run_continuous(self, check_interval: int = 60):
        """
        Ejecuta el scheduler de forma continua
        
        Args:
            check_interval: Intervalo de verificación en segundos (default: 60)
        """
        logger.info("🔄 Iniciando scheduler en modo continuo")
        logger.info(f"   Intervalo de verificación: {check_interval} segundos")
        logger.info(f"   Zona horaria: {Config.TIMEZONE}")
        logger.info(f"   Presiona Ctrl+C para detener")
        logger.info("=" * 60)
        
        try:
            while True:
                self.run_once()
                
                # Calcular próxima ejecución
                next_run = datetime.now(self.timezone) + timedelta(seconds=check_interval)
                logger.info(f"\n⏰ Próxima verificación: {next_run.strftime('%d/%m/%Y %H:%M:%S')}")
                logger.info(f"💤 Esperando {check_interval} segundos...\n")
                
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            logger.info("\n\n🛑 Scheduler detenido por el usuario")
        except Exception as e:
            logger.error(f"\n\n❌ Error fatal en scheduler: {str(e)}")
    
    def _get_story_id(self, story: Dict) -> str:
        """Genera un ID único para una story basado en contenido, no en posición"""
        # Usar cuenta, media URL y fecha/hora programada como ID único
        # Esto evita duplicados incluso si cambia el orden en el Excel
        media_urls = story.get('media_urls', [])
        media_url = media_urls[0] if media_urls else ''
        cuenta = story.get('cuenta', '')
        scheduled = story['scheduled_datetime'].isoformat()
        return f"{story['platform']}_{cuenta}_{media_url}_{scheduled}"
    
    def _load_state(self) -> Dict:
        """Carga el estado de stories publicadas"""
        if self.state_file.exists():
            try:
                with open(self.state_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"⚠️  Error cargando estado: {str(e)}")
        return {}
    
    def _save_state(self):
        """Guarda el estado de stories publicadas"""
        try:
            self.state_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.state_file, 'w', encoding='utf-8') as f:
                json.dump(self.published_stories, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"❌ Error guardando estado: {str(e)}")
    
    def reset_state(self):
        """Resetea el estado (útil para testing)"""
        self.published_stories = {}
        if self.state_file.exists():
            self.state_file.unlink()
        logger.info("🔄 Estado reseteado")
