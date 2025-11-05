# Configuración Multi-Cuenta

## 📋 Descripción

Este sistema permite publicar stories automáticamente en **múltiples páginas de Facebook y cuentas de Instagram**, cada una con sus propias credenciales (access token e ID).

## 🔑 Cómo Funciona

### 1. Estructura de Credenciales en `config.py`

Cada cuenta tiene su propio `access_token` e `id`:

```python
FACEBOOK_PAGES = {
    'Woz': {
        'id': '107882962168029',
        'access_token': 'EAAc6rRGsknUBP0vGNFeE4H9cGkGhgDtxFZBFjab1uP3...'
    },
    'Oscar Muñoz': {
        'id': '109786584688812',
        'access_token': 'EAAc6rRGsknUBPz0k1YIpymS5pkGTvR2AOVZBTkoff3h...'
    },
    'Seraphine': {
        'id': '103363914913483',
        'access_token': 'EAAc6rRGsknUBP0N9cnYWXCtsZCOiCBkajsCQiq9fqbN...'
    }
}

INSTAGRAM_ACCOUNTS = {
    'oscar.webmaster': {
        'id': '17841457406429883',
        'access_token': 'EAAc6rRGsknUBPz0k1YIpymS5pkGTvR2AOVZBTkoff3h...'
    }
}
```

### 2. Columna "Cuenta" en Excel

En tus archivos Excel (tanto FB como IG), la columna **"Cuenta"** debe contener el **nombre exacto** de la cuenta tal como está configurado en `config.py`.

**Ejemplo de Excel para Facebook:**

| Cuenta       | Media                           | Tipo   | Fecha      | Hora  |
|--------------|---------------------------------|--------|------------|-------|
| Woz          | https://ejemplo.com/imagen1.jpg | storie | 15/11/25   | 10:00 |
| Oscar Muñoz  | https://ejemplo.com/video1.mp4  | storie | 15/11/25   | 11:00 |
| Seraphine    | https://ejemplo.com/imagen2.jpg | storie | 15/11/25   | 12:00 |

**Ejemplo de Excel para Instagram:**

| Cuenta           | Media                           | Tipo   | Fecha      | Hora  |
|------------------|---------------------------------|--------|------------|-------|
| oscar.webmaster  | https://ejemplo.com/imagen3.jpg | storie | 15/11/25   | 13:00 |

### 3. Cómo el Sistema Selecciona las Credenciales

Cuando el sistema lee una fila del Excel:

1. **Lee la columna "Cuenta"** (ej: "Oscar Muñoz")
2. **Busca esa cuenta en `config.py`**
3. **Obtiene el `id` y `access_token` específicos** de esa cuenta
4. **Publica usando esas credenciales**

## 🚀 Configuración Paso a Paso

### Paso 1: Agregar Nuevas Cuentas

Edita `config.py` y agrega tus cuentas:

```python
FACEBOOK_PAGES = {
    'Nombre Página 1': {
        'id': 'TU_PAGE_ID_1',
        'access_token': 'TU_TOKEN_1'
    },
    'Nombre Página 2': {
        'id': 'TU_PAGE_ID_2',
        'access_token': 'TU_TOKEN_2'
    },
}

INSTAGRAM_ACCOUNTS = {
    'username1': {
        'id': 'TU_IG_ACCOUNT_ID_1',
        'access_token': 'TU_TOKEN_1'
    },
    'username2': {
        'id': 'TU_IG_ACCOUNT_ID_2',
        'access_token': 'TU_TOKEN_2'
    },
}
```

### Paso 2: Obtener Access Tokens

Cada página/cuenta puede tener un token diferente. Para obtenerlos:

1. Ve a [Facebook Graph API Explorer](https://developers.facebook.com/tools/explorer/)
2. Selecciona tu aplicación
3. Selecciona la página/cuenta específica
4. Genera el token con los permisos necesarios:
   - `pages_manage_posts`
   - `pages_read_engagement`
   - `instagram_basic`
   - `instagram_content_publish`

### Paso 3: Configurar Archivos Excel

En `config.py`, especifica qué archivos Excel procesar:

```python
FACEBOOK_EXCEL_FILES = [
    'data/fb/stories_noviembre_fb.xlsx',
    'data/fb/stories_diciembre_fb.xlsx',
]

INSTAGRAM_EXCEL_FILES = [
    'data/ig/stories_noviembre_ig.xlsx',
]
```

### Paso 4: Preparar tus Excels

Asegúrate de que la columna **"Cuenta"** tenga el nombre **exacto** de la cuenta:

- ✅ Correcto: `Oscar Muñoz` (coincide con config.py)
- ❌ Incorrecto: `oscar muñoz` (minúsculas)
- ❌ Incorrecto: `Oscar Munoz` (sin tilde)

## 🧪 Probar la Configuración

Ejecuta el comando de prueba para verificar que todas las cuentas están correctamente configuradas:

```bash
python main.py test
```

Esto probará la conexión con cada cuenta y mostrará:
- ✅ Si la conexión es exitosa
- ❌ Si hay errores de configuración

## 📝 Ejemplo Completo

### config.py
```python
FACEBOOK_PAGES = {
    'Mi Tienda': {
        'id': '123456789',
        'access_token': 'EAAc6rRGsknUBP...'
    },
    'Mi Blog': {
        'id': '987654321',
        'access_token': 'EAAc6rRGsknUBP...'
    }
}

FACEBOOK_EXCEL_FILES = [
    'data/fb/stories_noviembre.xlsx'
]
```

### stories_noviembre.xlsx
| Cuenta    | Media                           | Tipo   | Fecha      | Hora  |
|-----------|---------------------------------|--------|------------|-------|
| Mi Tienda | https://ejemplo.com/promo1.jpg  | storie | 15/11/25   | 10:00 |
| Mi Blog   | https://ejemplo.com/articulo.mp4| storie | 15/11/25   | 11:00 |
| Mi Tienda | https://ejemplo.com/promo2.jpg  | storie | 15/11/25   | 12:00 |

**Resultado:**
- Story 1 se publica en "Mi Tienda" con su token
- Story 2 se publica en "Mi Blog" con su token
- Story 3 se publica en "Mi Tienda" con su token

## ⚠️ Notas Importantes

1. **Nombres exactos**: El nombre en la columna "Cuenta" debe coincidir EXACTAMENTE con el nombre en `config.py`
2. **Tokens únicos**: Cada cuenta puede (y debería) tener su propio access token
3. **Validación**: El sistema valida automáticamente que cada cuenta tenga `id` y `access_token` configurados
4. **Seguridad**: Nunca compartas tus access tokens. Considera usar variables de entorno en producción

## 🔧 Comandos Útiles

```bash
# Probar conexión con todas las cuentas
python main.py test

# Ver estado y cuentas configuradas
python main.py status

# Ejecutar un ciclo de publicación
python main.py run

# Ejecutar continuamente
python main.py continuous
```

## ❓ Solución de Problemas

### Error: "No se encontró configuración de página de Facebook para: X"
- **Causa**: El nombre en el Excel no coincide con `config.py`
- **Solución**: Verifica que el nombre sea exactamente igual (mayúsculas, tildes, espacios)

### Error: "Token inválido para página 'X'"
- **Causa**: El access token es muy corto o inválido
- **Solución**: Genera un nuevo token desde Graph API Explorer

### Error: "Falta 'id' o 'access_token' para página 'X'"
- **Causa**: La configuración está incompleta
- **Solución**: Asegúrate de que cada cuenta tenga tanto `id` como `access_token`
