import requests
import base64
import sys
import os
from PIL import Image
import io

def image_to_base64(image_obj):
    buffered = io.BytesIO()
    image_obj.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode('utf-8')

def call_glm_ocr(image_base64, prompt):
    url = "http://127.0.0.1:8080/v1/chat/completions"
    payload = {
        "model": "glm-ocr",
        "messages": [
            {"role": "user", "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image_base64}"}}
            ]}
        ],
        "temperature": 0.01
    }
    try:
        response = requests.post(url, json=payload, timeout=60)
        return response.json()['choices'][0]['message']['content']
    except:
        return "Error en este segmento."

def main():
    if len(sys.argv) < 2:
        print("Uso: python test_segmentado_grid.py <archivo.webp>")
        return

    img_path = sys.argv[1]
    img = Image.open(img_path).convert("RGB")
    w, h = img.size

    # --- DEFINICIÓN DE LA REJILLA (GRID) ---
    # Fila 1: Encabezado (Datos del cliente y periodo) - Top 28%
    fila1 = img.crop((0, 0, w, int(h * 0.28)))
    
    # Fila 2: Información Financiera (Dividida en 2 columnas) - Del 28% al 60%
    fila2_izq = img.crop((0, int(h * 0.28), w // 2, int(h * 0.60)))  # Rendimiento/Comisiones
    fila2_der = img.crop((w // 2, int(h * 0.28), w, int(h * 0.60)))  # Comportamiento/Inversiones
    
    # Fila 3: Detalle de Movimientos - Del 60% al final
    fila3 = img.crop((0, int(h * 0.60), w, h))

    print(f"Segmentando {img_path} en 4 bloques estratégicos...")

    # Ejecución en orden
    header = call_glm_ocr(image_to_base64(fila1), "Extract bank header info: Account number, Client name, and Date period.")
    inf_fin = call_glm_ocr(image_to_base64(fila2_izq), "Extract 'Información Financiera' and 'Comisiones' into a markdown table.")
    comp = call_glm_ocr(image_to_base64(fila2_der), "Extract 'Comportamiento' and 'Inversiones' into a markdown table.")
    movs = call_glm_ocr(image_to_base64(fila3), "Extract transaction details. Columns: Fecha, Descripción, Referencia, Cargos, Abonos, Saldo.")

    # Consolidación
    final_output = f"# ESTADO DE CUENTA PROCESADO (GRID MODE)\n\n"
    final_output += f"## 1. ENCABEZADO\n{header}\n\n"
    final_output += f"## 2. INFO FINANCIERA (IZQ)\n{inf_fin}\n\n"
    final_output += f"## 3. COMPORTAMIENTO (DER)\n{comp}\n\n"
    final_output += f"## 4. MOVIMIENTOS\n{movs}"

    with open("resultado_grid.md", "w") as f:
        f.write(final_output)
    
    print("\n✅ Procesamiento de rejilla completo. Revisa 'resultado_grid.md'")

if __name__ == "__main__":
    main()
