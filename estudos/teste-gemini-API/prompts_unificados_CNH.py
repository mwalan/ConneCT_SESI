#RESULTADO FINAL: Nao foi possivel chegar em um prompt que faca a validacao e extracao do conteudo de forma direta.
#SOLUCAO: Manter 2 prompts separados, 1 para validar com base na estrutura do documento e outro para extrair dados.

import google.generativeai as genai
from PIL import Image
import os
import json

genai.configure(api_key="AIzaSyDJdeCB1Sop1WFRT2oLdyjHJ3omWX7306M")

#------------------------------------------------------------------------------------------------
def all_in_one(caminho_imagem_cnh: str):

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
    se ela nao for retorne a seguinte mensagem:
    "CNH Invalida!"

    ESTE PROXIMO PASSO SO DEVE SER REALIZADO CASO O PASSO ANTERIOR NAO TENHA JULGADO COMO CNH INVALIDA

    caso ela seja faca o seguinte:
    Analise a imagem desta CNH brasileira e extraia as seguintes informações em formato JSON.
    Se uma informação não estiver claramente visível ou não existir, use "N/A" para o valor.
    Os campos desejados são:
    - NOME_COMPLETO
    - CPF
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

    """

    response = model.generate_content([prompt,img])

    if response.text.strip() == "CNH Invalida!":
        return False
    else:
        print("Enviando requisição para a API Gemini...")

        try:
            response = model.generate_content([prompt, img])

            # A resposta pode vir com ```json ... ``` ou apenas o JSON direto.
            # Vamos tentar limpar isso.
            #print("saida: ",model.count_tokens(response.text))
            raw_text = response.text

            # Tentativa de extrair o JSON do texto
            json_start_index = raw_text.find('{')
            json_end_index = raw_text.rfind('}') + 1

            if json_start_index != -1 and json_end_index != -1 and json_start_index < json_end_index:
                json_str = raw_text[json_start_index:json_end_index]
                try:
                    dados_extraidos = json.loads(json_str)
                    print("Dados extraídos com sucesso (JSON):")
                    return dados_extraidos
                except json.JSONDecodeError as e:
                    print(f"Erro ao decodificar JSON: {e}")
                    print("Retornando texto bruto da API:")
                    return raw_text
            else:
                print("Não foi possível encontrar um objeto JSON na resposta. Retornando texto bruto:")
                return raw_text

        except Exception as e:
            print(f"Erro ao chamar a API Gemini: {e}")
            if hasattr(e, 'response') and hasattr(e.response, 'prompt_feedback'):
                print(f"Prompt Feedback: {e.response.prompt_feedback}")
            return f"Erro na API: {str(e)}"
        

def gemini_rg_validator(img_bytes, document_data):
    img = Image.open(io.BytesIO(img_bytes))
    model = genai.GenerativeModel('gemini-2.0-flash-lite')

    prompt = """Analise a imagem anexada deste documento e compare sua estrutura visual e os campos presentes com o layout padrão de uma documento de Registro Geral (RG) brasileiro.

    Por favor, identifique:
    1.  Se os campos principais esperados em um RG (como Nome, Registro Geral, Data de Nascimento, Data de Expedição, Filiação, Naturalidade, Foto, Digital do Polegar Direito, CPF) estão presentes e em posições aproximadamente corretas.
    2.  Se o layout geral, incluindo a disposição dos blocos de informação, cores predominantes (se visíveis e relevantes) e a presença de elementos gráficos típicos (como o brasão da República ou inscrições oficiais) parecem consistentes com os modelos conhecidos de RG.
    3.  Se há algum elemento visual que pareça obviamente deslocado, ausente, ou inconsistente com o que se espera de um RG.

    Entendo que esta é uma análise visual da estrutura e não uma autenticação da validade ou veracidade do documento. Gostaria de saber se a estrutura visual geral é compatível com a de uma RG e se há alguma discrepância óbvia no layout ou nos campos visíveis.

    Se o documento não possui os campos esperados ou não parece visualmente uma CNH brasileira, retorne apenas a seguinte mensagem:
    "RG Invalido!"

    Caso contrário, analise a imagem e extraia as seguintes informações em formato JSON:
    - NOME_COMPLETO
    - CPF
    - REGISTRO_GERAL
    - DATA_NASCIMENTO (formato DD/MM/AAAA)
    - DATA_EXPEDICAO_RG (formato DD/MM/AAAA)
    - NATURALIDADE
    - NOME_PAI (se disponível)
    - NOME_MAE
    - DOC_ORIGEM_RG (Ex: CERT. NASC.)

    Se uma informação não estiver claramente visível ou não existir, use "N/A" para o valor.

    Exemplo de JSON esperado (preencha com os dados da imagem):
    {
      "NOME_COMPLETO": "JOÃO DA SILVA",
      "CPF": "123.456.789-00",
      "REGISTRO_GERAL": "01234567890",
      "DATA_NASCIMENTO": "01/01/1980",
      "DATA_EXPEDICAO_RG": "15/03/2001",
      "NATURALIDADE": "VITÓRIA/ES",
      "NOME_PAI": "N/A",
      "NOME_MAE": "MARIA DA SILVA",
      "DOC_ORIGEM_RG": "SSP/SP 12.345.678-9",
    }

    Lembre-se que o JSON não deve ser produzido se os campos estiverem faltando ou se a imagem não for um RG brasileiro.
    """

    response = model.generate_content([img, prompt])

    if response.text.strip() == "RG Invalido!":
        return {"result": "invalid", "details": "Documento não legível ou não é uma CNH."}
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
    caminho_da_imagem = "data/docs-web/cnh_falsa.jpg"

    if not os.path.exists(caminho_da_imagem):
        print(f"Arquivo de imagem de exemplo '{caminho_da_imagem}' não encontrado.")
        print("Por favor, adicione uma imagem de CNH com este nome no diretório do script,")
        print("ou altere a variável 'caminho_da_imagem' para o caminho correto.")
    else:
        resultado = all_in_one(caminho_da_imagem)
        if resultado:
            if isinstance(resultado, dict):
                    print("\n--- DADOS ESTRUTURADOS ---")
                    for chave, valor in resultado.items():
                        print(f"{chave}: {valor}")
            else:
                print("\n--- TEXTO BRUTO RETORNADO ---")
                print(resultado)
        else:
            print("O documento enviado nao eh uma CNH, tente novamente com um documento valido!")
