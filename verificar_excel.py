"""
Script de ayuda para verificar que los archivos Excel tengan el formato correcto
y que las cuentas en la columna "Cuenta" coincidan con config.py
"""

import pandas as pd
from config import Config
import os

def verificar_excel(file_path: str, platform: str):
    """
    Verifica un archivo Excel y muestra información sobre las cuentas
    
    Args:
        file_path: Ruta al archivo Excel
        platform: 'facebook' o 'instagram'
    """
    print(f"\n{'='*70}")
    print(f"📄 Verificando: {file_path}")
    print(f"{'='*70}")
    
    if not os.path.exists(file_path):
        print(f"❌ ERROR: El archivo no existe")
        return
    
    try:
        # Leer Excel
        df = pd.read_excel(file_path)
        
        # Verificar columnas requeridas
        required_columns = ['Cuenta', 'Media', 'Tipo', 'Fecha', 'Hora']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            print(f"❌ ERROR: Faltan columnas requeridas: {', '.join(missing_columns)}")
            print(f"   Columnas encontradas: {', '.join(df.columns.tolist())}")
            return
        
        print(f"✅ Columnas correctas: {', '.join(required_columns)}")
        print(f"\n📊 Estadísticas:")
        print(f"   Total de filas: {len(df)}")
        
        # Obtener cuentas únicas
        cuentas_en_excel = df['Cuenta'].dropna().unique().tolist()
        print(f"   Cuentas únicas encontradas: {len(cuentas_en_excel)}")
        
        # Verificar cada cuenta
        print(f"\n🔍 Verificación de cuentas:")
        
        if platform == 'facebook':
            cuentas_config = Config.FACEBOOK_PAGES
        else:
            cuentas_config = Config.INSTAGRAM_ACCOUNTS
        
        for cuenta in cuentas_en_excel:
            cuenta_str = str(cuenta).strip()
            count = len(df[df['Cuenta'] == cuenta])
            
            if cuenta_str in cuentas_config:
                account_data = cuentas_config[cuenta_str]
                print(f"   ✅ '{cuenta_str}' - {count} stories")
                print(f"      ID: {account_data['id']}")
                print(f"      Token: {account_data['access_token'][:20]}...")
            else:
                print(f"   ❌ '{cuenta_str}' - {count} stories")
                print(f"      ERROR: No encontrada en config.py")
                print(f"      Cuentas disponibles en config: {list(cuentas_config.keys())}")
        
        # Mostrar primeras filas como ejemplo
        print(f"\n📋 Primeras 3 filas del Excel:")
        print(df[['Cuenta', 'Media', 'Tipo', 'Fecha', 'Hora']].head(3).to_string(index=False))
        
    except Exception as e:
        print(f"❌ ERROR leyendo Excel: {str(e)}")

def main():
    """Función principal"""
    print("\n" + "="*70)
    print("🔍 VERIFICADOR DE ARCHIVOS EXCEL - MULTI-CUENTA")
    print("="*70)
    
    # Verificar archivos de Facebook
    print("\n\n📘 ARCHIVOS DE FACEBOOK:")
    print("-" * 70)
    for file_path in Config.FACEBOOK_EXCEL_FILES:
        verificar_excel(file_path, 'facebook')
    
    # Verificar archivos de Instagram
    print("\n\n📷 ARCHIVOS DE INSTAGRAM:")
    print("-" * 70)
    for file_path in Config.INSTAGRAM_EXCEL_FILES:
        verificar_excel(file_path, 'instagram')
    
    # Resumen de configuración
    print("\n\n" + "="*70)
    print("📊 RESUMEN DE CONFIGURACIÓN")
    print("="*70)
    
    print(f"\n📘 Páginas de Facebook configuradas ({len(Config.FACEBOOK_PAGES)}):")
    for page_name, page_data in Config.FACEBOOK_PAGES.items():
        print(f"   - {page_name}")
        print(f"     ID: {page_data['id']}")
        print(f"     Token: {page_data['access_token'][:20]}...")
    
    print(f"\n📷 Cuentas de Instagram configuradas ({len(Config.INSTAGRAM_ACCOUNTS)}):")
    for username, account_data in Config.INSTAGRAM_ACCOUNTS.items():
        print(f"   - {username}")
        print(f"     ID: {account_data['id']}")
        print(f"     Token: {account_data['access_token'][:20]}...")
    
    print("\n" + "="*70)
    print("✅ Verificación completada")
    print("="*70)
    print("\n💡 Consejos:")
    print("   1. Los nombres en 'Cuenta' deben coincidir EXACTAMENTE con config.py")
    print("   2. Verifica mayúsculas, minúsculas, tildes y espacios")
    print("   3. Si hay errores, edita el Excel o config.py según corresponda")
    print("\n")

if __name__ == "__main__":
    main()
