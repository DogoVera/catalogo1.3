import re

def generar_formato_original():
    try:
        # Leer el archivo txt
        with open('nuevosurls.txt', 'r', encoding='utf-8') as file:
            urls = [line.strip() for line in file if line.strip()]
        
        # Agrupar por producto
        productos = {}
        for url in urls:
            match = re.search(r'p(\d+)-img(\d+)', url)
            if match:
                p_num = match.group(1)
                img_num = int(match.group(2))
                
                if p_num not in productos:
                    productos[p_num] = []
                productos[p_num].append({'num': img_num, 'url': url})
        
        # Generar output en formato con paréntesis
        output_lines = ["const rawProducts = `"]
        
        for p_num in sorted(productos.keys(), key=int):
            output_lines.append(f"(PRODUCTO{p_num}")
            
            # Ordenar imágenes por número
            imagenes_ordenadas = sorted(productos[p_num], key=lambda x: x['num'])
            for img in imagenes_ordenadas:
                output_lines.append(img['url'])
            
            output_lines.append(")")
            output_lines.append("")  # línea en blanco
        
        output_lines.append("`;")
        
        # Guardar en archivo .js
        with open('productos_formateado.js', 'w', encoding='utf-8') as output_file:
            output_file.write('\n'.join(output_lines))
        
        print("✅ Archivo 'productos_formateado.js' creado con éxito!")
        print(f"📦 Productos procesados: {len(productos)}")
        
    except FileNotFoundError:
        print("❌ Error: Archivo 'nuevosurls.txt' no encontrado")
    except Exception as e:
        print(f"❌ Error: {e}")

# Ejecutar
if __name__ == "__main__":
    generar_formato_original()