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
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image_base64}"}}
                ]
            }
        ],
        "temperature": 0.01
    }
    response = requests.post(url, json=payload)
    return response.json()['choices'][0]['message']['content'] if response.status_code == 200 else f"Error: {response.text}"

def main():
    if len(sys.argv) < 2:
        print("Uso: python test_segmentado.py <estado_cuenta.png>")
        return

    img_path = sys.argv[1]
    img = Image.open(img_path)
    width, height = img.size

    # --- SEGMENTACIÓN ---
    # 1. Resumen Izquierdo (Rendimientos/Comisiones)
    # Corte aproximado: mitad izquierda, parte superior (hasta el 55% de la altura)
    resumen_izq = img.crop((0, 0, width // 2, int(height * 0.55)))
    
    # 2. Resumen Derecho (Comportamiento/Saldos)
    # Corte aproximado: mitad derecha, parte superior
    resumen_der = img.crop((width // 2, 0, width, int(height * 0.55)))
    
    # 3. Movimientos (Parte inferior completa)
    movimientos = img.crop((0, int(height * 0.55), width, height))

    print(f"--- Procesando Segmentos de {img_path} ---")

    # Procesar cada parte con un prompt específico
    print("[1/3] Extrayendo Resumen Financiero Izquierdo...")
    data_izq = call_glm_ocr(image_to_base64(resumen_izq), "Extract financial performance and commissions into a markdown table.")

    print("[2/3] Extrayendo Comportamiento Derecho...")
    data_der = call_glm_ocr(image_to_base64(resumen_der), "Extract account behavior and balances into a markdown table.")

    print("[3/3] Extrayendo Detalle de Movimientos...")
    data_mov = call_glm_ocr(image_to_base64(movimientos), "Extract the transaction list into a markdown table with columns: Fecha, Descripción, Referencia, Cargos, Abonos, Saldo.")

    # --- UNIR RESULTADOS ---
    final_report = f"# ANALISIS SEGMENTADO: {img_path}\n\n"
    final_report += "## RESUMEN IZQUIERDO\n" + data_izq + "\n\n"
    final_report += "## RESUMEN DERECHO\n" + data_der + "\n\n"
    final_report += "## MOVIMIENTOS\n" + data_mov

    with open("resultado_final_pro.md", "w") as f:
        f.write(final_report)

    print("\n✅ ¡Listo! Revisa 'resultado_final_pro.md'")

if __name__ == "__main__":
    main()
