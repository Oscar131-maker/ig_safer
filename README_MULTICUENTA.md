# 📱 Sistema de Automatización Multi-Cuenta para Facebook e Instagram Stories

Sistema completo para publicar stories automáticamente en **múltiples páginas de Facebook y cuentas de Instagram**, cada una con sus propias credenciales.

## 🎯 Características Principales

- ✅ **Multi-cuenta**: Publica en múltiples páginas de Facebook e Instagram
- ✅ **Credenciales por cuenta**: Cada cuenta tiene su propio `access_token` e `id`
- ✅ **Programación desde Excel**: Define qué publicar, cuándo y en qué cuenta
- ✅ **Soporte para imágenes y videos**: Maneja ambos tipos de media
- ✅ **Rate limit inteligente**: Detecta y maneja límites de API automáticamente
- ✅ **Zona horaria configurable**: Soporta cualquier zona horaria
- ✅ **Logs detallados**: Seguimiento completo de todas las operaciones

## 🚀 Inicio Rápido

### 1. Configurar Cuentas

Edita `config.py` y agrega tus cuentas:

```python
FACEBOOK_PAGES = {
    'Nombre Página 1': {
        'id': '123456789',
        'access_token': 'EAAc6rRGsknUBP...'
    },
    'Nombre Página 2': {
        'id': '987654321',
        'access_token': 'EAAc6rRGsknUBP...'
    }
}

INSTAGRAM_ACCOUNTS = {
    'username1': {
        'id': '17841457406429883',
        'access_token': 'EAAc6rRGsknUBP...'
    }
}
```

### 2. Configurar Archivos Excel

En `config.py`, especifica qué archivos Excel procesar:

```python
FACEBOOK_EXCEL_FILES = [
    'data/fb/stories_noviembre_fb.xlsx',
]

INSTAGRAM_EXCEL_FILES = [
    'data/ig/stories_noviembre_ig.xlsx',
]
```

### 3. Preparar Excel

Crea tus archivos Excel con estas columnas:

| Cuenta       | Media                           | Tipo   | Fecha      | Hora  |
|--------------|---------------------------------|--------|------------|-------|
| Nombre Página 1 | https://ejemplo.com/imagen.jpg | storie | 15/11/25   | 10:00 |
| Nombre Página 2 | https://ejemplo.com/video.mp4  | storie | 15/11/25   | 11:00 |

**IMPORTANTE**: El nombre en la columna "Cuenta" debe coincidir **EXACTAMENTE** con el nombre en `config.py`.

### 4. Verificar Configuración

```bash
# Verificar que los Excels estén correctos
python verificar_excel.py

# Probar conexión con las APIs
python main.py test
```

### 5. Ejecutar

```bash
# Ejecutar un ciclo de publicación
python main.py run

# Ejecutar continuamente (cada 60 segundos)
python main.py continuous

# Ejecutar cada 5 minutos
python main.py continuous -i 300
```

## 📚 Comandos Disponibles

```bash
# Probar conexión con todas las cuentas
python main.py test

# Ver estado del sistema
python main.py status

# Ejecutar un ciclo de publicación
python main.py run

# Ejecutar continuamente
python main.py continuous [-i SEGUNDOS]

# Resetear estado (volver a publicar todo)
python main.py reset

# Limpiar stories antiguas (>7 días)
python main.py clean

# Verificar formato de Excels
python verificar_excel.py
```

## 🔧 Estructura del Proyecto

```
IG Automate Posting/
├── config.py                      # Configuración principal (EDITAR AQUÍ)
├── main.py                        # Punto de entrada
├── excel_reader.py                # Lector de archivos Excel
├── publishers.py                  # Publicadores de FB e IG
├── scheduler.py                   # Programador de publicaciones
├── verificar_excel.py             # Script de verificación
├── CONFIGURACION_MULTICUENTA.md   # Documentación detallada
├── data/
│   ├── fb/                        # Archivos Excel de Facebook
│   │   └── stories_noviembre_fb.xlsx
│   └── ig/                        # Archivos Excel de Instagram
│       └── stories_noviembre_ig.xlsx
└── logs/
    └── automation.log             # Logs del sistema
```

## 📋 Formato del Excel

### Columnas Requeridas

1. **Cuenta**: Nombre de la cuenta (debe coincidir con config.py)
2. **Media**: URL de la imagen o video
3. **Tipo**: Tipo de publicación (normalmente "storie")
4. **Fecha**: Fecha de publicación (formato: dd/mm/yy o dd/mm/yyyy)
5. **Hora**: Hora de publicación (formato: HH:MM)

### Ejemplo

| Cuenta       | Media                                    | Tipo   | Fecha    | Hora  |
|--------------|------------------------------------------|--------|----------|-------|
| Oscar Muñoz  | https://ejemplo.com/promo1.jpg           | storie | 15/11/25 | 10:00 |
| Woz          | https://ejemplo.com/video1.mp4           | storie | 15/11/25 | 11:30 |
| Seraphine    | https://ejemplo.com/promo2.jpg           | storie | 15/11/25 | 14:00 |

## 🔑 Obtener Access Tokens

### Para Facebook Pages:

1. Ve a [Facebook Graph API Explorer](https://developers.facebook.com/tools/explorer/)
2. Selecciona tu aplicación
3. Selecciona "Get Page Access Token"
4. Elige la página específica
5. Genera token con permisos:
   - `pages_manage_posts`
   - `pages_read_engagement`
   - `pages_show_list`

### Para Instagram:

1. La cuenta de Instagram debe estar conectada a una página de Facebook
2. Usa el mismo proceso que Facebook
3. Permisos adicionales:
   - `instagram_basic`
   - `instagram_content_publish`

### Obtener IDs:

**Para Facebook Page ID:**
```bash
# Usando Graph API Explorer
GET /me/accounts
```

**Para Instagram Account ID:**
```bash
# Usando Graph API Explorer
GET /{page-id}?fields=instagram_business_account
```

## 🛠️ Solución de Problemas

### Error: "No se encontró configuración de página de Facebook para: X"

**Causa**: El nombre en el Excel no coincide con `config.py`

**Solución**:
1. Ejecuta `python verificar_excel.py` para ver las diferencias
2. Asegúrate de que el nombre sea exactamente igual (mayúsculas, tildes, espacios)

### Error: "Token inválido"

**Causa**: El access token expiró o es inválido

**Solución**:
1. Genera un nuevo token desde Graph API Explorer
2. Actualiza `config.py` con el nuevo token
3. Ejecuta `python main.py test` para verificar

### Error: Rate Limit

**Causa**: Has excedido el límite de llamadas a la API

**Solución**:
- El sistema detecta automáticamente rate limits y espera
- Reduce la frecuencia de publicaciones
- Espera 5-10 minutos antes de reintentar

### Stories no se publican

**Causa**: Múltiples posibles

**Solución**:
1. Ejecuta `python main.py status` para ver el estado
2. Verifica los logs en `logs/automation.log`
3. Ejecuta `python main.py test` para probar conexiones
4. Verifica que las URLs de media sean accesibles públicamente

## 📊 Monitoreo

### Ver Logs en Tiempo Real

```bash
# Windows PowerShell
Get-Content logs/automation.log -Wait -Tail 50

# Linux/Mac
tail -f logs/automation.log
```

### Ver Estado del Sistema

```bash
python main.py status
```

Muestra:
- Número de stories cargadas
- Stories pendientes de publicación
- Stories ya publicadas
- Próximas publicaciones programadas

## 🔒 Seguridad

1. **Nunca compartas tus access tokens**
2. **No subas `config.py` a repositorios públicos**
3. **Usa variables de entorno en producción**:

```python
# Ejemplo con variables de entorno
FACEBOOK_PAGES = {
    'Mi Página': {
        'id': os.getenv('FB_PAGE_ID'),
        'access_token': os.getenv('FB_PAGE_TOKEN')
    }
}
```

## 📝 Notas Importantes

1. **Zona Horaria**: Por defecto usa `America/Managua`. Cámbiala en `config.py` si es necesario.

2. **Formato de Fecha**: Soporta múltiples formatos:
   - `dd/mm/yy` (15/11/25)
   - `dd/mm/yyyy` (15/11/2025)
   - `yyyy-mm-dd` (2025-11-15)

3. **URLs de Media**: Deben ser públicamente accesibles (HTTP/HTTPS)

4. **Tamaño de Videos**: Máximo 1GB para stories

5. **Duración de Videos**: Máximo 60 segundos para stories

## 🚀 Despliegue en Producción

### Railway / Heroku

1. Configura las variables de entorno
2. Usa el `Procfile` incluido
3. Asegúrate de tener un volumen persistente para logs

### Ejecución Local Continua

```bash
# Ejecutar en background (Windows)
Start-Process python -ArgumentList "main.py continuous" -WindowStyle Hidden

# Ejecutar en background (Linux/Mac)
nohup python main.py continuous > output.log 2>&1 &
```

## 📞 Soporte

Para más información, consulta:
- `CONFIGURACION_MULTICUENTA.md` - Guía detallada de configuración
- `logs/automation.log` - Logs del sistema
- [Facebook Graph API Documentation](https://developers.facebook.com/docs/graph-api)

## 📄 Licencia

Este proyecto es de uso privado.
