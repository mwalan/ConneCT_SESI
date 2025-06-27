import google.generativeai as genai
from PIL import Image
import os
import json

genai.configure(api_key="AIzaSyDJdeCB1Sop1WFRT2oLdyjHJ3omWX7306M")

def validar_cnh(caminho_imagem_cnh: str):
    try:
        img = Image.open(caminho_imagem_cnh)
    except FileNotFoundError:
        print(f"Erro: Imagem nao encontrada em {caminho_imagem_cnh}")
        return False
    except Exception as e:
        print(f"Erro ao abrir imagem: {e}")
        return False

    model = genai.GenerativeModel('gemini-2.0-flash-lite')
    prompt = """
    Analise a imagem anexada deste documento e compare sua estrutura visual e os campos presentes com o layout padrão de uma Carteira Nacional de Habilitação (CNH) brasileira.

    Por favor, identifique:
    1.  Se os campos principais esperados em uma CNH (como Nome, CPF, Data de Nascimento, Número de Registro, Validade, Categoria, Foto, Assinatura, QR Code) estão presentes e em posições aproximadamente corretas.
    2.  Se o layout geral, incluindo a disposição dos blocos de informação, cores predominantes (se visíveis e relevantes) e a presença de elementos gráficos típicos (como o brasão da República ou inscrições oficiais) parecem consistentes com os modelos conhecidos de CNH.
    3.  Se há algum elemento visual que pareça obviamente deslocado, ausente, ou inconsistente com o que se espera de uma CNH.

    Entendo que esta é uma análise visual da estrutura e não uma autenticação da validade ou veracidade do documento. Gostaria de saber se a estrutura visual geral é compatível com a de uma CNH e se há alguma discrepância óbvia no layout ou nos campos visíveis.
    se for retorne a seguinte mensagem:
    "CNH Valida!"
    se ela nao for retorne a seguinte mensagem:
    "CNH Invalida!"
    """

    # print("Texto Validacao: ",model.count_tokens(prompt))

    response = model.generate_content([prompt,img])

    #print(repr(response.text))

    if response.text.strip() == "CNH Invalida!":  #response.text sempre vem com um \n no final, solucao: .strip()
        return False
    else:
        return True


# --- Função para processar a CNH ---
def gemini_CNH_validator(caminho_imagem_cnh: str):
    """
    Envia uma imagem de CNH para a API Gemini e tenta extrair os dados.
    Retorna um dicionário com os dados extraídos ou o texto bruto se o parsing falhar.
    """
    try:
        print(f"Processando imagem: {caminho_imagem_cnh}")
        img = Image.open(caminho_imagem_cnh)
    except FileNotFoundError:
        print(f"Erro: Imagem não encontrada em {caminho_imagem_cnh}")
        return None
    except Exception as e:
        print(f"Erro ao abrir a imagem: {e}")
        return None

     #set da criatividade da IA para 0
    generation_config = {
        "temperature": 0
    }

    model = genai.GenerativeModel(model_name='gemini-2.0-flash-lite', generation_config = generation_config)

    # Prompt detalhado para guiar o modelo
    # Adaptar os campos conforme a necessidade e o que for mais comum na CNH
    prompt = """
    Analise a imagem deste documento de CNH brasileira e extraia as seguintes informações em formato JSON. 

    Se uma informação não estiver claramente visível, não existir no modelo ou estiver ilegível, use "N/A" para o valor correspondente.

    Os campos desejados são:

    - NOME_COMPLETO
    - CPF
    - RG
    - NUMERO_REGISTRO_CNH
    - DATA_NASCIMENTO (formato DD/MM/AAAA)
    - DATA_EMISSAO_CNH (formato DD/MM/AAAA)
    - DATA_VALIDADE_CNH (formato DD/MM/AAAA)
    - CATEGORIA_HABILITACAO
    - NOME_PAI (se disponível)
    - NOME_MAE
    - RG_ORGAO_EMISSOR_UF (Ex: SSP/SP)
    - LOCAL_EMISSAO_CNH (Cidade/UF da emissão)
    - OBSERVAGOES (o campo "Observações" da CNH, se houver)

    Exemplo de JSON esperado (preencha com os dados da imagem):
    {
      "NOME_COMPLETO": "JOÃO DA SILVA",
      "CPF": "123.456.789-00",
      "RG": 1.234.567"
      "NUMERO_REGISTRO_CNH": "01234567890",
      "DATA_NASCIMENTO": "01/01/1980",
      "DATA_EMISSAO_CNH": "15/03/2022",
      "DATA_VALIDADE_CNH": "15/03/2032",
      "CATEGORIA_HABILITACAO": "AB",
      "NOME_PAI": "N/A",
      "NOME_MAE": "MARIA DA SILVA",
      "RG_ORGAO_EMISSOR_UF": "SSP/SP 12.345.678-9",
      "LOCAL_EMISSAO_CNH": "SÃO PAULO/SP",
      "OBSERVACOES": "EXERCE ATIVIDADE REMUNERADA"
    }

    Lembre-se que o JSON não deve ser produzido se os campos estiverem faltando ou se a imagem não for um RG brasileiro.
    """

    print("Enviando requisição para a API Gemini...")
    print("entrada: ",model.count_tokens([prompt, img]))
    print("texto: ", model.count_tokens(prompt))
    print("imagem: ",model.count_tokens(img))
    response = model.generate_content([img, prompt])

    print("saida: ",model.count_tokens(response.text))

    if response.text.strip() == "CNH Invalido!":
        return {"result": "invalid", "details": "Documento não legível ou não é um documento de CNH."}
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
    caminho_da_imagem = "data/docs-web/cnh/cnh3.jpg"

    if not os.path.exists(caminho_da_imagem):
        print(f"Arquivo de imagem de exemplo '{caminho_da_imagem}' não encontrado.")
        print("Por favor, adicione uma imagem de CPF com este nome no diretório do script,")
        print("ou altere a variável 'caminho_da_imagem' para o caminho correto.")
    else:
        resultado = gemini_CNH_validator(caminho_da_imagem)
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