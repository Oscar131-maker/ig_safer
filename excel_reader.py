"""
Módulo para leer y parsear archivos Excel con contenido programado.
"""

import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional
import os
from config import Config
import pytz

class ExcelReader:
    """Clase para leer y procesar archivos Excel de contenido programado"""
    
    def __init__(self, timezone: str = Config.TIMEZONE):
        """
        Inicializa el lector de Excel
        
        Args:
            timezone: Zona horaria para interpretar las fechas (default: Nicaragua)
        """
        self.timezone = pytz.timezone(timezone)
    
    def read_stories_file(self, file_path: str, platform: str) -> List[Dict]:
        """
        Lee un archivo Excel de stories y retorna una lista de contenidos programados
        
        Args:
            file_path: Ruta al archivo Excel
            platform: 'facebook' o 'instagram'
            
        Returns:
            Lista de diccionarios con la información de cada story
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"No se encontró el archivo: {file_path}")
        
        try:
            # Leer el archivo Excel
            df = pd.read_excel(file_path)
            
            # Validar columnas requeridas
            required_columns = ['Cuenta', 'Media', 'Tipo', 'Fecha', 'Hora']
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                raise ValueError(f"Faltan columnas requeridas: {', '.join(missing_columns)}")
            
            # Procesar cada fila
            stories = []
            for index, row in df.iterrows():
                try:
                    story = self._process_story_row(row, platform, index)
                    if story:
                        stories.append(story)
                except Exception as e:
                    print(f"⚠️  Error procesando fila {index + 2}: {str(e)}")
                    continue
            
            return stories
            
        except Exception as e:
            raise Exception(f"Error leyendo archivo Excel: {str(e)}")
    
    def _process_story_row(self, row: pd.Series, platform: str, index: int) -> Optional[Dict]:
        """
        Procesa una fila del Excel y retorna un diccionario con la información
        
        Args:
            row: Fila del DataFrame
            platform: 'facebook' o 'instagram'
            index: Índice de la fila
            
        Returns:
            Diccionario con información del story o None si hay error
        """
        # Validar que no sea una fila vacía
        if pd.isna(row['Cuenta']) or pd.isna(row['Media']):
            return None
        
        # Extraer información básica
        cuenta = str(row['Cuenta']).strip()
        media_urls = str(row['Media']).strip()
        tipo = str(row['Tipo']).strip().lower() if not pd.isna(row['Tipo']) else 'storie'
        
        # Procesar fecha y hora
        scheduled_datetime = self._parse_datetime(row['Fecha'], row['Hora'])
        if not scheduled_datetime:
            raise ValueError(f"Fecha u hora inválida en fila {index + 2}")
        
        # Determinar el tipo de media (imagen o video)
        media_type = self._detect_media_type(media_urls)
        
        # Construir el diccionario de story
        story = {
            'cuenta': cuenta,
            'media_urls': media_urls.split(',') if ',' in media_urls else [media_urls],
            'tipo': tipo,
            'scheduled_datetime': scheduled_datetime,
            'media_type': media_type,
            'platform': platform,
            'status': 'pending',
            'row_index': index + 2  # +2 porque Excel empieza en 1 y tiene header
        }
        
        return story
    
    def _parse_datetime(self, fecha, hora) -> Optional[datetime]:
        """
        Parsea fecha y hora del Excel a un objeto datetime con timezone
        
        Args:
            fecha: Fecha en formato dd/mm/yy o datetime
            hora: Hora en formato HH:MM o time
            
        Returns:
            Objeto datetime con timezone o None si hay error
        """
        try:
            # Si fecha ya es datetime
            if isinstance(fecha, datetime):
                date_obj = fecha
            else:
                # Intentar parsear diferentes formatos de fecha
                fecha_str = str(fecha).strip()
                for fmt in ['%d/%m/%y', '%d/%m/%Y', '%Y-%m-%d']:
                    try:
                        date_obj = datetime.strptime(fecha_str, fmt)
                        break
                    except ValueError:
                        continue
                else:
                    return None
            
            # Si hora ya es time
            if isinstance(hora, pd.Timestamp):
                time_obj = hora.time()
            elif hasattr(hora, 'hour'):  # Es un objeto time
                time_obj = hora
            else:
                # Parsear hora como string
                hora_str = str(hora).strip()
                time_obj = datetime.strptime(hora_str, '%H:%M').time()
            
            # Combinar fecha y hora
            combined = datetime.combine(date_obj.date(), time_obj)
            
            # Agregar timezone
            localized = self.timezone.localize(combined)
            
            return localized
            
        except Exception as e:
            print(f"Error parseando fecha/hora: {e}")
            return None
    
    def _detect_media_type(self, media_url: str) -> str:
        """
        Detecta si el media es imagen o video basado en la extensión
        
        Args:
            media_url: URL del media
            
        Returns:
            'IMAGE' o 'VIDEO'
        """
        # Tomar solo la primera URL si hay múltiples
        first_url = media_url.split(',')[0].strip().lower()
        
        video_extensions = ['.mp4', '.mov', '.avi', '.mkv', '.webm', '.flv']
        image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp']
        
        for ext in video_extensions:
            if ext in first_url:
                return 'VIDEO'
        
        for ext in image_extensions:
            if ext in first_url:
                return 'IMAGE'
        
        # Por defecto, asumir imagen
        return 'IMAGE'
    
    def get_pending_stories(self, stories: List[Dict], current_time: datetime = None) -> List[Dict]:
        """
        Filtra stories que deben publicarse ahora
        
        Args:
            stories: Lista de stories
            current_time: Tiempo actual (default: ahora)
            
        Returns:
            Lista de stories que deben publicarse
        """
        if current_time is None:
            current_time = datetime.now(self.timezone)
        
        pending = []
        for story in stories:
            if story['status'] == 'pending':
                scheduled = story['scheduled_datetime']
                # Publicar si la hora programada ya pasó (con margen de 5 minutos)
                if scheduled <= current_time:
                    pending.append(story)
        
        return pending
    
    def mark_as_published(self, story: Dict):
        """Marca un story como publicado"""
        story['status'] = 'published'
        story['published_at'] = datetime.now(self.timezone)
    
    def mark_as_failed(self, story: Dict, error: str):
        """Marca un story como fallido"""
        story['status'] = 'failed'
        story['error'] = error
        story['failed_at'] = datetime.now(self.timezone)
