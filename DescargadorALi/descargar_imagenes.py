import requests
import os
import sys
from PIL import Image
import io
from urllib.parse import urlparse

def crear_carpeta_imagenes():
    """Crea la carpeta 'imagenes' si no existe"""
    carpeta = "imagenes"
    if not os.path.exists(carpeta):
        os.makedirs(carpeta)
        print(f"✓ Carpeta '{carpeta}' creada")
    return carpeta

def leer_urls_desde_archivo(archivo="url.txt"):
    """Lee las URLs desde un archivo de texto con diagnóstico"""
    urls = []
    
    # Verificar si el archivo existe
    if not os.path.exists(archivo):
        print(f"✗ ERROR: El archivo '{archivo}' NO EXISTE")
        print(f"  Ruta actual: {os.path.abspath('.')}")
        print(f"  Archivos en la carpeta:")
        for f in os.listdir('.'):
            print(f"    - {f}")
        return urls
    
    print(f"✓ Archivo '{archivo}' encontrado")
    print(f"  Tamaño: {os.path.getsize(archivo)} bytes")
    print(f"  Ruta completa: {os.path.abspath(archivo)}")
    
    try:
        # Intentar con diferentes codificaciones
        codificaciones = ['utf-8', 'latin-1', 'cp1252', 'utf-16']
        
        for codificacion in codificaciones:
            try:
                with open(archivo, 'r', encoding=codificacion) as f:
                    contenido = f.read()
                print(f"  Codificación detectada: {codificacion}")
                break
            except UnicodeDecodeError:
                continue
        else:
            # Si ninguna codificación funciona, leer como bytes
            with open(archivo, 'rb') as f:
                contenido = f.read().decode('utf-8', errors='ignore')
            print("  Codificación: bytes (con ignorar errores)")
        
        # Mostrar primeras líneas para diagnóstico
        lineas = contenido.split('\n')
        print(f"  Total de líneas: {len(lineas)}")
        print(f"  Primeras 3 líneas:")
        for i, linea in enumerate(lineas[:3], 1):
            print(f"    Línea {i}: '{linea[:50]}...'" if len(linea) > 50 else f"    Línea {i}: '{linea}'")
        
        # Procesar líneas
        for num_linea, linea in enumerate(lineas, 1):
            # Limpiar la línea
            url = linea.strip()
            
            # Ignorar líneas vacías o comentarios
            if not url:
                continue
            if url.startswith('#'):
                continue
                
            # Validar que sea una URL
            if url.startswith(('http://', 'https://')):
                urls.append(url)
            else:
                print(f"  ⚠ Línea {num_linea} ignorada (no es URL válida): {url[:50]}...")
        
        print(f"✓ URLs válidas encontradas: {len(urls)}")
        
    except Exception as e:
        print(f"✗ Error leyendo el archivo: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
    
    return urls

def descargar_y_convertir(urls, carpeta_destino="imagenes"):
    """
    Descarga imágenes y las convierte a JPG en la carpeta especificada
    """
    if not urls:
        print("✗ No hay URLs para procesar")
        return
    
    for i, url in enumerate(urls, 1):
        try:
            print(f"\n[{i}/{len(urls)}] Procesando: {url[:60]}...")
            
            # Obtener nombre base
            parsed_url = urlparse(url)
            original_name = os.path.basename(parsed_url.path)
            
            if not original_name:
                original_name = f"imagen_{i}"
            
            # Crear nombre para JPG
            if original_name.endswith('.jpg_.avif'):
                base_name = original_name.replace('.jpg_.avif', '')
            elif original_name.endswith('.png_.avif'):
                base_name = original_name.replace('.png_.avif', '')
            elif original_name.endswith('.avif'):
                base_name = original_name.replace('.avif', '')
            else:
                base_name = original_name
            
            # Asegurar extensión .jpg
            if not base_name.lower().endswith('.jpg'):
                base_name = f"{base_name}.jpg"
            
            # Ruta completa
            jpg_filename = os.path.join(carpeta_destino, base_name)
            
            # Verificar si ya existe
            if os.path.exists(jpg_filename):
                print(f"  ⚡ Ya existe, omitiendo: {base_name}")
                continue
            
            # Descargar imagen
            print(f"  Descargando...")
            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()
            
            # Guardar temporalmente para diagnóstico
            temp_size = len(response.content)
            print(f"  Tamaño descargado: {temp_size/1024:.1f} KB")
            
            # Intentar abrir con PIL
            try:
                image = Image.open(io.BytesIO(response.content))
                print(f"  Formato detectado: {image.format}")
                
                # Convertir a RGB si es necesario
                if image.mode in ('RGBA', 'LA', 'P'):
                    background = Image.new('RGB', image.size, (255, 255, 255))
                    if image.mode == 'P':
                        image = image.convert('RGBA')
                    background.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
                    image = background
                elif image.mode != 'RGB':
                    image = image.convert('RGB')
                
                # Guardar como JPG
                image.save(jpg_filename, 'JPEG', quality=90)
                tamaño_final = os.path.getsize(jpg_filename) / 1024
                print(f"  ✓ Guardado: {base_name} ({tamaño_final:.1f} KB)")
                
            except Exception as img_error:
                print(f"  ⚠ Error procesando imagen: {img_error}")
                print(f"  Guardando como archivo binario...")
                # Guardar como archivo binario
                with open(jpg_filename, 'wb') as f:
                    f.write(response.content)
                print(f"  Guardado como binario: {base_name}")
            
        except requests.exceptions.RequestException as e:
            print(f"  ✗ Error de red: {e}")
        except Exception as e:
            print(f"  ✗ Error inesperado: {type(e).__name__}: {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("DESCARGADOR DE IMÁGENES A JPG")
    print("=" * 60)
    
    # Mostrar información del sistema
    print(f"Directorio actual: {os.path.abspath('.')}")
    print(f"Python version: {sys.version[:50]}")
    
    # 1. Crear carpeta de imágenes
    carpeta_imagenes = crear_carpeta_imagenes()
    
    # 2. Leer URLs desde archivo
    urls = leer_urls_desde_archivo()
    
    if not urls:
        print("\n⚠ No se encontraron URLs para procesar.")
        print("\nSOLUCIÓN: Verifica que:")
        print("  1. El archivo 'url.txt' esté en la misma carpeta que el script")
        print("  2. El archivo no esté vacío")
        print("  3. Las URLs comiencen con http:// o https://")
        print("\nEstructura esperada:")
        print("  tu_carpeta/")
        print("  ├── descargar_imagenes.py  ← Tu script")
        print("  └── url.txt                ← Archivo con URLs")
        
        # Crear archivo de ejemplo
        print("\n¿Quieres que cree un archivo url.txt de ejemplo? (s/n): ")
        respuesta = input().strip().lower()
        if respuesta == 's':
            with open('url.txt', 'w', encoding='utf-8') as f:
                f.write("# Ejemplo de archivo URL\n")
                f.write("https://ae-pic-a1.aliexpress-media.com/kf/Se77f95348d5f4c2cb16e3cab23c48f9ee.png_.avif\n")
                f.write("https://ae-pic-a1.aliexpress-media.com/kf/S117409d4b66d4ec69b2c7762f9e3534cU.jpg_960x960q75.jpg_.avif\n")
            print("✓ Archivo 'url.txt' de ejemplo creado")
            urls = leer_urls_desde_archivo()
    
    if urls:
        # 3. Descargar y convertir imágenes
        print(f"\n{'='*40}")
        print(f"Iniciando descarga de {len(urls)} imágenes...")
        print(f"{'='*40}")
        descargar_y_convertir(urls, carpeta_imagenes)
        
        print("\n" + "=" * 60)
        print("¡PROCESO COMPLETADO!")
        print(f"Imágenes guardadas en: '{carpeta_imagenes}/'")
        
        # Mostrar imágenes descargadas
        print(f"\nArchivos en '{carpeta_imagenes}':")
        if os.path.exists(carpeta_imagenes):
            archivos = os.listdir(carpeta_imagenes)
            for archivo in archivos[:10]:  # Mostrar primeros 10
                tamaño = os.path.getsize(os.path.join(carpeta_imagenes, archivo)) / 1024
                print(f"  - {archivo} ({tamaño:.1f} KB)")
            if len(archivos) > 10:
                print(f"  ... y {len(archivos) - 10} más")
        print("=" * 60)