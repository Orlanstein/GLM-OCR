import requests
import base64

def image_to_base64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode('utf-8')

# Configuración del servidor local que ya tienes corriendo
url = "http://127.0.0.1:8080/v1/chat/completions"
image_base64 = image_to_base64("chopo.webp")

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

print("Enviando imagen al servidor local de vLLM...")
response = requests.post(url, json=payload)

if response.status_code == 200:
    print("\n--- RESULTADO DEL OCR ---")
    print(response.json()['choices'][0]['message']['content'])
else:
    print(f"Error {response.status_code}: {response.text}")
