from google import genai
import PIL.Image
import io

class LLMClient:
    def __init__(self):
        # Tu API Key validada
        self.api_key = "AIzaSyDmzqfTIwOuduJ8XTCPqLfWNTfJU47JNLY"
        self.client = genai.Client(api_key=self.api_key)
        # Probamos con el nombre más simple posible
        self.model_id = "gemini-1.5-flash"

    async def extract_entities(self, prompt: str):
        try:
            # Intento normal
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=f"Lista solo los productos de supermercado aquí, separados por comas: {prompt}"
            )
            
            if response and response.text:
                return {"products": [p.strip() for p in response.text.split(",") if p.strip()]}
            return {"products": []}
            
        except Exception as e:
            print(f"DEBUG - Falló gemini-1.5-flash: {e}")
            # ÚLTIMO RECURSO: Listar modelos disponibles para ver cuál puedes usar
            try:
                print("Intentando listar modelos disponibles...")
                for m in self.client.models.list():
                    if 'generateContent' in m.supported_methods:
                        print(f"Modelo disponible encontrado: {m.name}")
                        # Intentamos usar este modelo encontrado
                        response = self.client.models.generate_content(
                            model=m.name,
                            contents=f"Extrae productos: {prompt}"
                        )
                        return {"products": [p.strip() for p in response.text.split(",") if p.strip()]}
            except Exception as e2:
                print(f"Error crítico: No se pudo ni listar modelos: {e2}")
            
            return {"products": []}

    async def analyze_image_and_recommend(self, image_bytes):
        try:
            img = PIL.Image.open(io.BytesIO(image_bytes))
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=["Analiza la imagen.", img]
            )
            return response.text
        except:
            return "Error en análisis visual."