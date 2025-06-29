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

    Formato de Saída Desejado:
    Gere uma resposta em formato JSON com a seguinte chave:
        "legibilidade": Uma string que pode ser "legível", "parcialmente_legível" ou "ilegível".
    """

    print("Enviando requisição para a API Gemini...")
    try:
        response = model.generate_content([img, prompt])
        response_text = response.text.strip()
        print(f"Resposta bruta da API: {response_text}")

        # --- CORREÇÃO AQUI ---
        # Remove os delimitadores do bloco de código Markdown
        cleaned_response = response_text.replace("```json", "").replace("```", "").strip()
        print(f"Resposta limpa para parsing: {cleaned_response}")

        # Tenta carregar a string JSON limpa em um dicionário Python
        response_json = json.loads(cleaned_response)
        
        # Verifica se a chave 'legibilidade' existe no dicionário
        if "legibilidade" in response_json:
            legibilidade_resultado = response_json["legibilidade"]
            print(f"Resultado de legibilidade extraído do JSON: {legibilidade_resultado}")
            # Retorna o resultado no formato esperado
            return {"result": legibilidade_resultado}
        else:
            print("Erro: A chave 'legibilidade' não foi encontrada na resposta JSON.")
            return {"result": "ilegível - erro na resposta da API"}

    except json.JSONDecodeError:
        print(f"Erro: Resposta da API não é um JSON válido. Resposta: {response.text.strip()}")
        return {"result": "ilegível - erro de formatação"}
    except Exception as e:
        print(f"Ocorreu um erro ao gerar o conteúdo ou processar a resposta: {e}")
        return {"result": "ilegível - erro desconhecido"}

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