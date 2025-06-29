import google.generativeai as genai
from PIL import Image
import os
import json

genai.configure(api_key="AIzaSyDJdeCB1Sop1WFRT2oLdyjHJ3omWX7306M")

def is_readable(caminho_imagem: str):
    """
    Analisa a legibilidade do texto em uma imagem usando a API Gemini.

    Args:
        caminho_imagem: O caminho para o arquivo de imagem.

    Returns:
        Um dicionário com o resultado da legibilidade ou None em caso de erro.
    """
    try:
        img = Image.open(caminho_imagem)
    except FileNotFoundError:
        print(f"Erro: Imagem nao encontrada em {caminho_imagem}")
        return None
    except Exception as e:
        print(f"Erro ao abrir imagem: {e}")
        return None

    # Define a criatividade da IA para 0
    generation_config = {
        "temperature": 0
    }

    # Define o modelo Gemini-2.0-flash-lite
    model = genai.GenerativeModel(model_name='gemini-2.0-flash-lite', generation_config=generation_config)

    prompt = """
    1 - Analise a imagem anexada, que contém um documento.

    2 - Sua tarefa é determinar a legibilidade do texto presente na imagem.

    3 - Avalie os seguintes critérios:
        Foco: O texto está nítido ou borrado?
        Iluminação: A imagem está bem iluminada? Existem sombras que obscurecem partes do texto? Há reflexos (brilho) de flash?
        Contraste: O contraste entre o texto e o fundo é suficiente? O texto é legível ou se mistura com o fundo?
        Angulação: A imagem foi tirada de um ângulo que distorce o texto e o torna ilegível?
        Qualidade da imagem: A resolução é alta o suficiente para ler o texto? Existem artefatos de compressão ou ruído?
        Integridade do documento: O documento está completamente visível na imagem? Faltam bordas ou partes do texto?

    A sua resposta deve ser:
    legivel
    ou
    ilegivel
    
    """

    print("Enviando requisição para a API Gemini...")
    # print("entrada: ",model.count_tokens([prompt, img]))
    # print("texto: ", model.count_tokens(prompt))
    # print("imagem: ",model.count_tokens(img))
    response = model.generate_content([img, prompt])
    # print(response.text)
    # print("saida: ",model.count_tokens(response.text))

    if response.text.strip() == "legivel":
        return{
            "result": "valid",
            "details": {
                "status": "legivel"
            }
        }
        
    else:
        return{
            "result": "invalid",
            "details": {
                "status": "ilegivel"
            }
        }
       


if __name__ == "__main__":
    caminho_da_imagem = "data/docs-web/cnh/cnh_tremida.jpg"

    if not os.path.exists(caminho_da_imagem):
        print(f"Arquivo de imagem de exemplo '{caminho_da_imagem}' não encontrado.")
        print("Por favor, adicione uma imagem com este nome no diretório do script,")
        print("ou altere a variável 'caminho_da_imagem' para o caminho correto.")
    else:
        resultado = is_readable(caminho_da_imagem)
        if resultado:
            if isinstance(resultado, dict):
                print("\n--- DADOS ESTRUTURADOS ---")
                for chave, valor in resultado.items():
                    print(f"{chave}: {valor}")
            else:
                print("\n--- TEXTO BRUTO RETORNADO ---")
                print(resultado)
        else:
            print("Ocorreu um erro ao verificar a legibilidade do documento.")