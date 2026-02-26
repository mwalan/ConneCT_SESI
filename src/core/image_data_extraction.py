import json
from io import BytesIO
from typing import List

import fitz  # PyMuPDF

# from google import genai
from PIL import Image

from src.core.files import FileData
from src.core.llm.types import LLMProvider, LLMResponse

# client = genai.Client(api_key="AIzaSyAQmcfT-WRo28KVGRQDu_YzmRBQkPBK8JE")


def _pdf2img(img_bytes):
    """
    Transforma o pdf em uma imagem concatenando as páginas. Essa solucao eh um quebra galho porque as APIs dos sistemas de IA generativa estao falhando com documentos PDFs que contem imagens e textos. TODO: Investigar a causa do problema porque essa solucao nao eh escalavel para documentos longos.
    """
    pdf = fitz.open(stream=img_bytes)
    page_images = []

    for page in pdf:
        # Render page to an image at 300 DPI
        pix = page.get_pixmap(dpi=300)
        # Convert to a PIL image
        page_img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        page_images.append(page_img)

    if not page_images:
        raise Exception("PDF file has no pages or content to process.")

    # Combine all page images into a single vertical image
    total_height = sum(img.height for img in page_images)
    max_width = max(img.width for img in page_images)

    img = Image.new("RGB", (max_width, total_height))

    y_offset = 0
    for page_img in page_images:
        img.paste(page_img, (0, y_offset))
        y_offset += page_img.height

    return img


def pil_to_bytes(img: Image.Image, format: str = "PNG") -> bytes:
    buffer = BytesIO()
    img.save(buffer, format=format)
    return buffer.getvalue()


def image_data_extractor(
    llm: LLMProvider, img, mime_type: str, fields: List[str], contraints: List[str]
):
    # set da criatividade da IA para 0
    # generation_config = {"temperature": 0}

    if "pdf" in mime_type:
        # img = genai.upload_file(img, mime_type=mime_type)
        img = _pdf2img(
            img
        )  # TODO: mover para um lugar melhor e encontrar uma solucao melhor para pdfs.
    else:
        img = Image.open(img)

    # uniformiza formato para imagens e pdfs
    img_bytes = pil_to_bytes(img, format="PNG")
    file_data = FileData.from_bytes(img_bytes, mime_type="image/png")

    prompt = f"""
        Extraia os seguintes campos da imagem e os retorne como um json.
        Uso o nome do campo como a chave no json, seguindo o formato passado na lista.
        Se uma informação não estiver claramente visível, não existir ou estiver ilegível, use "N/A" para o valor correspondente.
        Fields: {fields}
        Se o doc não obedecer a lista de restrições abaixo, responda 'Documento Invalido'.
        {contraints}
    """

    response: LLMResponse = llm.generate(prompt, imgs=[file_data])

    if response.text.strip() == "Documento Invalido":
        return {"result": "invalid", "details": "Documento não legível ou inválido."}
    else:

        try:
            # A resposta pode vir com ```json ... ``` ou apenas o JSON direto.
            # Vamos tentar limpar isso.
            # print("saida: ",model.count_tokens(response.text))
            raw_text = response.text

            # Tentativa de extrair o JSON do texto
            json_start_index = raw_text.find("{")
            json_end_index = raw_text.rfind("}") + 1

            if (
                json_start_index != -1
                and json_end_index != -1
                and json_start_index < json_end_index
            ):
                json_str = raw_text[json_start_index:json_end_index]
                try:
                    dados_extraidos = json.loads(json_str)
                    print("Dados extraídos com sucesso (JSON):", dados_extraidos)
                    result = {
                        "result": "valid",
                        "details": {
                            "status": "json extraido com sucesso",
                            "dados": dados_extraidos,
                        },
                    }
                    return result

                except json.JSONDecodeError:
                    result = {
                        "result": "invalid",
                        "details": {
                            "status": "Erro ao decodificar o JSON.",
                            "dados": raw_text,
                        },
                    }
                    return result
            else:
                result = {
                    "result": "invalid",
                    "details": {
                        "status": "Resultado não é um JSON.",
                        "dados": raw_text,
                    },
                }
                return result

        except Exception as e:

            print(f"Erro ao chamar a API Gemini: {e}")
            if hasattr(e, "response") and hasattr(e.response, "prompt_feedback"):
                print(f"Prompt Feedback: {e.response.prompt_feedback}")

            result = {
                "result": "invalid",
                "details": {
                    "status": "Erro ao chamar a API do Gemini.",
                    "dados": str(e),
                },
            }

            return result
