import google.generativeai as genai
from PIL import Image
import os
import json

genai.configure(api_key="AIzaSyDJdeCB1Sop1WFRT2oLdyjHJ3omWX7306M")


def gemini_rg_validator(caminho_imagem_rg: str):
    try:
        img = Image.open(caminho_imagem_rg)
    except FileNotFoundError:
        print(f"Erro: Imagem nao encontrada em {caminho_imagem_rg}")
        return False
    except Exception as e:
        print(f"Erro ao abrir imagem: {e}")
        return False
    #set da criatividade da IA para 0
    generation_config = {
        "temperature": 0
    }

    model = genai.GenerativeModel(model_name='gemini-2.0-flash-lite', generation_config = generation_config)

    prompt = """Analise a imagem deste documento de Registro Geral (RG) brasileiro e extraia as seguintes informações em formato JSON. 

    Se uma informação não estiver claramente visível, não existir no modelo da certidão ou estiver ilegível, use "N/A" para o valor correspondente.

    Os campos desejados são:

    - NOME_COMPLETO
    - CPF (Se presente)
    - REGISTRO_GERAL (Número de Registro Geral)
    - DATA_NASCIMENTO (formato DD/MM/AAAA)
    - DATA_EXPEDICAO_RG (formato DD/MM/AAAA)
    - NATURALIDADE (Cidade e Estado de Nascimento da Pessoa)
    - NOME_COMPLETO_PAI (se disponível, primeiro nome no setor "Filiação")
    - NOME_COMPLETO_MAE (se tiver nome do pai, segundo nome no setor "Filiação")
    - DOC_ORIGEM_RG (Documento de Origem das informações do RG e onde foi expedido)

    Se uma informação não estiver claramente visível ou não existir, use "N/A" para o valor.

    Exemplo de JSON esperado (preencha com os dados da imagem):
    {
      "NOME_COMPLETO": "JOÃO DA SILVA",
      "CPF": "123.456.789-10"
      "REGISTRO_GERAL": "0.123.456",
      "DATA_NASCIMENTO": "01/01/1980",
      "DATA_EXPEDICAO_RG": "15/03/2001",
      "NATURALIDADE": "VITÓRIA/ES",
      "NOME_COMPLETO_PAI": "LUCAS DA SILVA",
      "NOME_COMPLETO_MAE": "MARIA DA SILVA",
      "DOC_ORIGEM_RG": "CERT. NASC. 49545 FL 65 LV 103 J.AMORIM JUNIOR VITORIA - ES - 02.01.1980",
    }

    Lembre-se que o JSON não deve ser produzido se os campos estiverem faltando ou se a imagem não for um RG brasileiro.
    """

    print("entrada: ",model.count_tokens([prompt, img]))
    print("texto: ", model.count_tokens(prompt))
    print("imagem: ",model.count_tokens(img))
    response = model.generate_content([img, prompt])

    print("saida: ",model.count_tokens(response.text))

    if response.text.strip() == "RG Invalido!":
        return {"result": "invalid", "details": "Documento não legível ou não é um documento de RG."}
    else:

        try:
            # A resposta pode vir com ```json ... ``` ou apenas o JSON direto.
            # Vamos tentar limpar isso.
            # print("saida: ",model.count_tokens(response.text))
            raw_text = response.text

            # Tentativa de extrair o JSON do texto
            json_start_index = raw_text.find('{')
            json_end_index = raw_text.rfind('}') + 1

            if json_start_index != -1 and json_end_index != -1 and json_start_index < json_end_index:
                json_str = raw_text[json_start_index:json_end_index]
                try:
                    dados_extraidos = json.loads(json_str)
                    print("Dados extraídos com sucesso (JSON):", dados_extraidos)
                    return {
                        "result": "invalid",
                        "details": {
                            "status": "json extraido com sucesso",
                            "dados": dados_extraidos
                        }
                    }

                except json.JSONDecodeError:
                    return {
                        "result": "invalid",
                        "details": {
                            "status": "Erro ao decodificar o JSON.",
                            "dados": raw_text
                        }
                    }
            else:
                return {
                    "result": "invalid",
                    "details": {
                        "status": "Resultado não é um JSON.",
                        "dados": raw_text
                    }
                }

        except Exception as e:

            print(f"Erro ao chamar a API Gemini: {e}")
            if hasattr(e, 'response') and hasattr(e.response, 'prompt_feedback'):
                print(f"Prompt Feedback: {e.response.prompt_feedback}")

            return {
                "result": "invalid",
                "details": {
                    "status": "Erro ao chamar a API do Gemini.",
                    "dados": str(e)
                }
            }
        


#------------------------------------------------------------------------------------------------
if __name__ == "__main__":
    caminho_da_imagem = "../../data/docs-web/rg/rg3.png"

    if not os.path.exists(caminho_da_imagem):
        print(f"Arquivo de imagem de exemplo '{caminho_da_imagem}' não encontrado.")
        print("Por favor, adicione uma imagem de CPF com este nome no diretório do script,")
        print("ou altere a variável 'caminho_da_imagem' para o caminho correto.")
    else:
        resultado = gemini_rg_validator(caminho_da_imagem)
        if resultado:
            if isinstance(resultado, dict):
                    print("\n--- DADOS ESTRUTURADOS ---")
                    for chave, valor in resultado.items():
                        print(f"{chave}: {valor}")
            else:
                print("\n--- TEXTO BRUTO RETORNADO ---")
                print(resultado)
        else:
            print("O documento enviado nao eh um RG, tente novamente com um documento valido!")