import requests
import base64
import sys
import os

def image_to_base64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode('utf-8')

def main():
    # 1. Validar que pasaste un archivo
    if len(sys.argv) < 2:
        print("Uso: python test_directo.py <nombre_de_la_imagen>")
        print("Ejemplo: python test_directo.py chopo.webp")
        return

    image_path = sys.argv[1]

    # 2. Validar que el archivo existe
    if not os.path.exists(image_path):
        print(f"Error: El archivo '{image_path}' no existe.")
        return

    # Configuración del servidor local
    url = "http://127.0.0.1:8080/v1/chat/completions"
    
    try:
        image_base64 = image_to_base64(image_path)
    except Exception as e:
        print(f"Error al leer la imagen: {e}")
        return

    payload = {
        "model": "glm-ocr",
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "Detect all text and tables in this image and output in markdown format."},
                    {"type": "image_url", "image_url": {"url": f"data:image/webp;base64,{image_base64}"}}
                ]
            }
        ],
        "temperature": 0.1
    }

    print(f"Procesando '{image_path}' localmente...")
    
    try:
        response = requests.post(url, json=payload)
        
        if response.status_code == 200:
            resultado = response.json()['choices'][0]['message']['content']
            
            # Imprimir en terminal
            print("\n--- RESULTADO ---")
            print(resultado)
            
            # Guardar automáticamente en un archivo con el mismo nombre pero .md
            nombre_salida = os.path.splitext(image_path)[0] + ".md"
            with open(nombre_salida, "w") as f:
                f.write(resultado)
            print(f"\n✅ Guardado exitosamente en: {nombre_salida}")
            
        else:
            print(f"Error del servidor {response.status_code}: {response.text}")
    except requests.exceptions.ConnectionError:
        print("Error: No se pudo conectar con el servidor vLLM. ¿Olvidaste encenderlo en la otra terminal?")

if __name__ == "__main__":
    main()
