

import os
import json
import io

from PIL import Image
import google.generativeai as genai


genai.configure(api_key="AIzaSyDJdeCB1Sop1WFRT2oLdyjHJ3omWX7306M")

# ------------------------------------------------------------------------------------------------

def gemini_cnh_validator(img_bytes, document_data):
    img = Image.open(io.BytesIO(img_bytes))
    model = genai.GenerativeModel('gemini-2.0-flash-lite')

    prompt = """Analise a imagem anexada deste documento e compare sua estrutura visual e os campos presentes com o layout padrão de uma Carteira Nacional de Habilitação (CNH) brasileira.

    Por favor, identifique:
    1.  Se os campos principais esperados em uma CNH (como Nome, CPF, Data de Nascimento, Número de Registro, Validade, Categoria, Foto, Assinatura, QR Code) estão presentes e em posições aproximadamente corretas.
    2.  Se o layout geral, incluindo a disposição dos blocos de informação, cores predominantes (se visíveis e relevantes) e a presença de elementos gráficos típicos (como o brasão da República ou inscrições oficiais) parecem consistentes com os modelos conhecidos de CNH.
    3.  Se há algum elemento visual que pareça obviamente deslocado, ausente, ou inconsistente com o que se espera de uma CNH.

    Entendo que esta é uma análise visual da estrutura e não uma autenticação da validade ou veracidade do documento. Gostaria de saber se a estrutura visual geral é compatível com a de uma CNH e se há alguma discrepância óbvia no layout ou nos campos visíveis.

    Se o documento não possui os campos esperados ou não parece visualmente uma CNH brasileira, retorne apenas a seguinte mensagem:
    "CNH Invalida!"

    Caso contrário, analise a imagem e extraia as seguintes informações em formato JSON:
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

    Se uma informação não estiver claramente visível ou não existir, use "N/A" para o valor.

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

    Lembre-se que o JSON não deve ser produzido se os campos estiverem faltando ou se a imagem não for uma CNH brasileira.
    """

    response = model.generate_content([img, prompt])

    if response.text.strip() == "CNH Invalida!":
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
