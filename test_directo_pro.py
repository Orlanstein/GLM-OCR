import requests
import base64
import sys
import os

def image_to_base64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode('utf-8')

def main():
    if len(sys.argv) < 2:
        print("Uso: python test_directo_pro.py <archivo_bbva.png>")
        return

    image_path = sys.argv[1]
    url = "http://127.0.0.1:8080/v1/chat/completions"
    
    image_base64 = image_to_base64(image_path)

    # PROMPT OPTIMIZADO PARA DOCUMENTOS FINANCIEROS COMPLEJOS
    prompt = (
        "You are an expert financial document parser. "
        "1. Analyze the layout of this bank statement. "
        "2. Extract all tables (financial summary, commissions, and transaction details) into clean Markdown tables. "
        "3. Keep the exact numerical values and dates. "
        "4. If a table has multiple columns like 'Fecha', 'Descripción', 'Cargos', 'Abonos', 'Saldo', ensure they are perfectly aligned in the output. "
        "5. Output ONLY the markdown content."
    )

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
        "temperature": 0.01, # Bajamos la temperatura para máxima precisión numérica
        "extra_body": {
            "repetition_penalty": 1.05 # Evita bucles en tablas largas
        }
    }

    print(f"Analizando documento complejo: {image_path}...")
    
    try:
        response = requests.post(url, json=payload, timeout=300)
        if response.status_code == 200:
            resultado = response.json()['choices'][0]['message']['content']
            print("\n--- RESULTADO ESTRUCTURADO ---")
            print(resultado)
            
            with open("resultado_financiero.md", "w") as f:
                f.write(resultado)
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Error de conexión: {e}")

if __name__ == "__main__":
    main()
