import os
import json
import io
import unicodedata
import re

from PIL import Image
import google.generativeai as genai


genai.configure(api_key="AIzaSyAQmcfT-WRo28KVGRQDu_YzmRBQkPBK8JE")

# ----------------------is_readable-----------------------------------------------


def is_readable(img):
    # Define a criatividade da IA para 0
    generation_config = {
        "temperature": 0
    }

    # Define o modelo Gemini-2.0-flash-lite
    model = genai.GenerativeModel(
        model_name='gemini-2.0-flash-lite', generation_config=generation_config)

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
        return {
            "result": "valid",
            "details": {
                "status": "legivel"
            }
        }

    else:
        return {
            "result": "invalid",
            "details": {
                "status": "ilegivel"
            }
        }

# --------------------------CNH----------------------------------


def gemini_cnh_validator(img, document_data):

    # set da criatividade da IA para 0
    generation_config = {
        "temperature": 0
    }

    model = genai.GenerativeModel(
        model_name='gemini-2.0-flash-lite', generation_config=generation_config)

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
    - REGISTRO_GERAL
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
      "REGISTRO_GERAL": "1.234.567"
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
                        "result": "valid",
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

# ----------------------------RG---------------------------------


def gemini_rg_validator(img, document_data):

    # set da criatividade da IA para 0
    generation_config = {
        "temperature": 0
    }

    model = genai.GenerativeModel(
        model_name='gemini-2.0-flash-lite', generation_config=generation_config)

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
                        "result": "valid",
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

# -------------------------CPF---------------------------------------


def gemini_cpf_validator(img, document_data):

    # set da criatividade da IA para 0
    generation_config = {
        "temperature": 0
    }

    model = genai.GenerativeModel(
        model_name='gemini-2.0-flash-lite', generation_config=generation_config)

    prompt = """Analise a imagem deste cartão de CPF brasileiro e extraia as seguintes informações em formato JSON.

    Se uma informação não estiver claramente visível, não existir no modelo do cartão ou estiver ilegível, use "N/A" para o valor correspondente.

    Os campos desejados são:

    - NOME_COMPLETO(Nome completo da pessoa)
    - CPF(Número presente no cartão)
    - DATA_NASCIMENTO (formato DD/MM/AAAA)


    Exemplo de JSON esperado (preencha com os dados da imagem):
    {
      "NOME_COMPLETO": "JOÃO DA SILVA",
      "CPF": "123.456.789-00",
      "DATA_NASCIMENTO": "01/01/1980",

    }

    Lembre-se que o JSON não deve ser produzido se os campos estiverem faltando ou se a imagem não for um cartão de CPF brasileiro.
    """

    response = model.generate_content([img, prompt])

    if response.text.strip() == "Cartão de CPF Invalido!":
        return {"result": "invalid", "details": "Documento não legível ou não é um cartão de CPF."}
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
                        "result": "valid",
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

# -------------------------CERTIDAO DE NASCIMENTO------------------------------------


def gemini_certidao_validator(img, document_data, _fields_to_check, _nome_do_campo):

    # set da criatividade da IA para 0
    generation_config = {
        "temperature": 0
    }

    model = genai.GenerativeModel(
        model_name='gemini-2.0-flash-lite', generation_config=generation_config)

    prompt = """
        Analise a imagem desta certidão de nascimento brasileira e extraia as seguintes informações em formato JSON.

        Se uma informação não estiver claramente visível, não existir no modelo da certidão ou estiver ilegível, use "N/A" para o valor correspondente.

        Os campos desejados são:

        NOME_COMPLETO: O nome completo da pessoa registrada.
        CPF: O número do CPF do registrado (presente em certidões mais recentes).
        MATRICULA: O número da matrícula da certidão (padrão de 16 dígitos).
        DATA_NASCIMENTO_POR_EXTENSO: A data de nascimento escrita por extenso.
        HORA_NASCIMENTO: A hora do nascimento (formato HH:MM).
        DATA_NASCIMENTO: A data de nascimento no formato DD/MM/AAAA.
        MUNICIPIO_NASCIMENTO: O município  o nascimento ocorreu (Ex: Rio de Janeiro).
        ESTADO_NASCIMENTO: O estado aonde o nascimento ocorreu(Ex: Rio de Janeiro).
        LOCAL_NASCIMENTO: O local específico do nascimento (hospital, casa, etc.).
        SEXO: O sexo do registrado (Masculino ou Feminino).
        FILIACAO_PAI: O nome completo do pai.
        FILIACAO_MAE: O nome completo da mãe.
        AVOS_PATERNOS: Os nomes completos dos avós paternos.
        AVOS_MATERNOS: Os nomes completos dos avós maternos.
        MUNICIPIO_REGISTRO_UF: O município e a unidade da federação onde o registro foi feito (Ex: São Paulo/SP).
        DATA_REGISTRO_POR_EXTENSO: A data em que o registro foi lavrado, por extenso.
        DATA_REGISTRO: A data do registro no formato DD/MM/AAAA.
        DATA_EMISSAO: A data em que a certidão foi emitida, no formato DD/MM/AAAA.
        NOME_DECLARANTE: O nome da pessoa que declarou o nascimento.
        OBSERVACOES_AVVERBACOES: Qualquer texto contido nos campos "Observações" ou "Averbações".

        Exemplo de JSON esperado (preencha com os dados da imagem):

        {
        "NOME_COMPLETO": "MARIA GONÇALVES PEREIRA",
        "CPF": "123.456.789-00",
        "MATRICULA": "123456 01 55 2023 1 00123 123 1234567-89",
        "DATA_NASCIMENTO_POR_EXTENSO": "Vinte e cinco de janeiro de dois mil e vinte e três",
        "HORA_NASCIMENTO": "14:30",
        "DATA_NASCIMENTO": "25/01/2023",
        "MUNICIPIO_NASCIMENTO": "VITÓRIA",
        "ESTADO_NASCIMENTO: "ESPÍRITO SANTO",
        "LOCAL_NASCIMENTO": "Hospital Santa Casa de Misericórdia de Vitória",
        "SEXO": "Feminino",
        "FILIACAO_PAI": "JOÃO PEREIRA",
        "FILIACAO_MAE": "ANA GONÇALVES PEREIRA",
        "AVOS_PATERNOS": "CARLOS PEREIRA e SOFIA PEREIRA",
        "AVOS_MATERNOS": "LUIZ GONÇALVES e HELENA GONÇALVES",
        "MUNICIPIO_REGISTRO_UF": "VILA VELHA/ES",
        "DATA_REGISTRO_POR_EXTENSO": "Vinte e sete de janeiro de dois mil e vinte e três",
        "DATA_REGISTRO": "27/01/2023",
        "DATA_EMISSAO": "28/01/2023",
        "NOME_DECLARANTE": "JOÃO PEREIRA",
        "OBSERVACOES_AVVERBACOES": "À margem do assento de nascimento de Maria Gonçalves Pereira, foi averbado o seu casamento com José de Almeida, realizado em 10/05/2045."
        }
    """

    response = model.generate_content([img, prompt])

    if response.text.strip() == "Certidão de Nascimento Invalida!":
        return {"result": "invalid", "details": "Documento não legível ou não é uma certidão de nascimento."}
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
                    result = {
                        "result": "valid",
                        "details": {
                            "status": "json extraido com sucesso",
                            "dados": dados_extraidos
                        }
                    }
                    return gemini_fields_check(result, document_data, _fields_to_check, _nome_do_campo, 'certidao de nascimento')

                except json.JSONDecodeError:
                    result = {
                        "result": "invalid",
                        "details": {
                            "status": "Erro ao decodificar o JSON.",
                            "dados": raw_text
                        }
                    }
                    return gemini_fields_check(result, document_data, _fields_to_check, _nome_do_campo, 'certidao de nascimento')
            else:
                result = {
                    "result": "invalid",
                    "details": {
                        "status": "Resultado não é um JSON.",
                        "dados": raw_text
                    }
                }
                return gemini_fields_check(result, document_data, _fields_to_check, _nome_do_campo, 'certidao de nascimento')

        except Exception as e:

            print(f"Erro ao chamar a API Gemini: {e}")
            if hasattr(e, 'response') and hasattr(e.response, 'prompt_feedback'):
                print(f"Prompt Feedback: {e.response.prompt_feedback}")

            result = {
                "result": "invalid",
                "details": {
                    "status": "Erro ao chamar a API do Gemini.",
                    "dados": str(e)
                }
            }
            return gemini_fields_check(result, document_data, _fields_to_check, _nome_do_campo, 'certidao de nascimento')

# ---------------------IDENTIDADE--------------------------------


def gemini_id_validator(img, document_data):

    # set da criatividade da IA para 0
    generation_config = {
        "temperature": 0
    }

    model = genai.GenerativeModel(
        model_name='gemini-2.0-flash-lite', generation_config=generation_config)

    prompt = """
    Analise a imagem desta identidade brasileira e extraia as seguintes informações em formato JSON.
    Se uma informação não estiver claramente visível ou não existir, use "N/A" para o valor.
    Os campos desejados são:
        - NOME_COMPLETO
        - CPF
        - NOME_SOCIAL
        - DATA_NASCIMENTO (formato DD/MM/AAAA)
        - DATA_EMISSAO (formato DD/MM/AAAA)
        - DATA_VALIDADE (formato DD/MM/AAAA)
        - SEXO (F ou M)
        - NACIONALIDADE (Ex: BRA)
        - NOME_PAI (se disponível)
        - NOME_MAE
        - NATURALIDADE(Cidade/UF)
        - LOCAL_EMISSAO (Cidade)
        - ORGAO_EXPEDITOR (Ex:SSP-SP)


    Se uma informação não estiver claramente visível ou não existir, use "N/A" para o valor.

    Exemplo de JSON esperado (preencha com os dados da imagem):
    {
      "NOME_COMPLETO": "JOÃO DA SILVA",
      "CPF": "123.456.789-00",
      "NOME_SOCIAL": "JOANA",
      "DATA_NASCIMENTO": "01/01/1980",
      "DATA_EMISSAO": "15/03/2022",
      "DATA_VALIDADE": "15/03/2032",
      "SEXO": "M",
      "NACIONALIDADE": "BRA"
      "NOME_PAI": "N/A",
      "NOME_MAE": "MARIA DA SILVA",
      "NATURALIDADE": "SÃO PAULO/SP"
      "LOCAL_EMISSAO": "SÃO PAULO",
      "ORGAO_EXPEDITOR": "SSP/SP 12.345.678-9",

    }
    """

    response = model.generate_content([img, prompt])

    if response.text.strip() == "Identidade Invalida!":
        return {"result": "invalid", "details": "Documento não legível ou não é uma identidade."}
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
                        "result": "valid",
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

# ---------------------DOCUMENTO GENERICO PARA CPF--------------------------------


def gemini_generic_cpf_validator(img, document_data, _fields_to_check, _nome_do_campo):

    # set da criatividade da IA para 0
    generation_config = {
        "temperature": 0
    }

    model = genai.GenerativeModel(
        model_name='gemini-2.0-flash-lite', generation_config=generation_config)

    prompt = """Analise a imagem deste documento brasileiro e extraia as seguintes informações em formato JSON.

    Se uma informação não estiver claramente visível, não existir no modelo do cartão ou estiver ilegível, use "N/A" para o valor correspondente.

    Os campos desejados são:

    - NOME_COMPLETO(Nome completo da pessoa)
    - CPF(Número pde CPF presente no documento)
    - DATA_NASCIMENTO (formato DD/MM/AAAA)


    Exemplo de JSON esperado (preencha com os dados da imagem):
    {
      "NOME_COMPLETO": "JOÃO DA SILVA",
      "CPF": "123.456.789-00",
      "DATA_NASCIMENTO": "01/01/1980",

    }

    Lembre-se que o JSON não deve ser produzido se os campos estiverem faltando.
    """

    response = model.generate_content([img, prompt])

    if response.text.strip() == "Documento Invalido!":
        return {"result": "invalid", "details": "Documento não legível ou identifica o CPF."}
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
                    result = {
                        "result": "valid",
                        "details": {
                            "status": "json extraido com sucesso",
                            "dados": dados_extraidos
                        }
                    }
                    return gemini_fields_check(result, document_data, _fields_to_check, _nome_do_campo, 'CPF')

                except json.JSONDecodeError:
                    result = {
                        "result": "invalid",
                        "details": {
                            "status": "Erro ao decodificar o JSON.",
                            "dados": raw_text
                        }
                    }
                    return gemini_fields_check(result, document_data, _fields_to_check, _nome_do_campo, 'CPF')
            else:
                result = {
                    "result": "invalid",
                    "details": {
                        "status": "Resultado não é um JSON.",
                        "dados": raw_text
                    }
                }
                return gemini_fields_check(result, document_data, _fields_to_check, _nome_do_campo, 'CPF')

        except Exception as e:

            print(f"Erro ao chamar a API Gemini: {e}")
            if hasattr(e, 'response') and hasattr(e.response, 'prompt_feedback'):
                print(f"Prompt Feedback: {e.response.prompt_feedback}")

            result = {
                "result": "invalid",
                "details": {
                    "status": "Erro ao chamar a API do Gemini.",
                    "dados": str(e)
                }
            }
            return gemini_fields_check(result, document_data, _fields_to_check, _nome_do_campo, 'CPF')

# ---------------------DOCUMENTO GENERICO PARA RG--------------------------------


def gemini_generic_rg_validator(img, document_data, _fields_to_check, _nome_do_campo):

    # set da criatividade da IA para 0
    generation_config = {
        "temperature": 0
    }

    model = genai.GenerativeModel(
        model_name='gemini-2.0-flash-lite', generation_config=generation_config)

    prompt = """Analise a imagem deste documento brasileiro que contém o Registro Geral de uma pessoa e extraia as seguintes informações em formato JSON.

    Se uma informação não estiver claramente visível, não existir no modelo do cartão ou estiver ilegível, use "N/A" para o valor correspondente.
    Leve em consideração que, se o documento for uma Carteira de Habilitação Nacional (CNH) o Registro Geral é mostrado no campo chamado "Doc. Identidade", enquanto o campo "Nº Registro" define o número de registro da CNH.

    Os campos desejados são:

    - NOME_COMPLETO(Nome completo da pessoa)
    - REGISTRO_GERAL(Número dde RG presente no documento)
    - DATA_NASCIMENTO (formato DD/MM/AAAA)


    Exemplo de JSON esperado (preencha com os dados da imagem):
    {
      "NOME_COMPLETO": "JOÃO DA SILVA",
      "REGISTRO_GERAL": "0.123.456",
      "DATA_NASCIMENTO": "01/01/1980",

    }

    Lembre-se que o JSON não deve ser produzido se os campos estiverem faltando.
    """

    response = model.generate_content([img, prompt])

    if response.text.strip() == "Documento Invalido!":
        return {"result": "invalid", "details": "Documento não legível ou identifica o RG."}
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
                    result = {
                        "result": "valid",
                        "details": {
                            "status": "json extraido com sucesso",
                            "dados": dados_extraidos
                        }
                    }
                    return gemini_fields_check(result, document_data, _fields_to_check, _nome_do_campo, 'RG')

                except json.JSONDecodeError:
                    result = {
                        "result": "invalid",
                        "details": {
                            "status": "Erro ao decodificar o JSON.",
                            "dados": raw_text
                        }
                    }
                    return gemini_fields_check(result, document_data, _fields_to_check, _nome_do_campo, 'RG')
            else:
                result = {
                    "result": "invalid",
                    "details": {
                        "status": "Resultado não é um JSON.",
                        "dados": raw_text
                    }
                }
                return gemini_fields_check(result, document_data, _fields_to_check, _nome_do_campo, 'RG')

        except Exception as e:

            print(f"Erro ao chamar a API Gemini: {e}")
            if hasattr(e, 'response') and hasattr(e.response, 'prompt_feedback'):
                print(f"Prompt Feedback: {e.response.prompt_feedback}")

            result = {
                "result": "invalid",
                "details": {
                    "status": "Erro ao chamar a API do Gemini.",
                    "dados": str(e)
                }
            }

            return gemini_fields_check(result, document_data, _fields_to_check, _nome_do_campo, 'RG')
        
# ---------------------DOCUMENTO DE CARTEIRA DE TRABALHO--------------------------------
        

def gemini_CTPS_validator(img, document_data, _fields_to_check, _nome_do_campo):
    #set da criatividade da IA para 0
    generation_config = {
        "temperature": 0
    }

    model = genai.GenerativeModel(model_name='gemini-2.0-flash-lite', generation_config = generation_config)

    prompt = """Analise a imagem deste documento de Carteira de Trabalho de uma pessoa e extraia as seguintes informações em formato JSON. 

    Se uma informação não estiver claramente visível, não existir no modelo do cartão ou estiver ilegível, use "N/A" para o valor correspondente. 

    - NOME_COMPLETO(Nome completo da pessoa)
    - CPF(Número de CPF presente no documento)
    - DATA_NASCIMENTO (formato DD/MM/AAAA)


    Exemplo de JSON esperado (preencha com os dados da imagem):
    {
      "NOME_COMPLETO": "JOÃO DA SILVA",
      "CPF": "012.345.678-91",
      "DATA_NASCIMENTO": "01/01/1980",
 
    }

    Lembre-se que o JSON não deve ser produzido se os campos estiverem faltando.
    """

    response = model.generate_content([img, prompt])

    if response.text.strip() == "Documento Invalido!":
        return {"result": "invalid", "details": "Documento não legível ou não identifica as informações."}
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
                    result = {
                        "result": "valid",
                        "details": {
                            "status": "json extraido com sucesso",
                            "dados": dados_extraidos
                        }
                    }
                    return gemini_fields_check(result,document_data,_fields_to_check,_nome_do_campo,'CTPS')

                except json.JSONDecodeError:
                    result = {
                        "result": "invalid",
                        "details": {
                            "status": "Erro ao decodificar o JSON.",
                            "dados": raw_text
                        }
                    }
                    return gemini_fields_check(result,document_data,_fields_to_check,_nome_do_campo,'CTPS')
            else:
                result = {
                    "result": "invalid",
                    "details": {
                        "status": "Resultado não é um JSON.",
                        "dados": raw_text
                    }
                }
                return gemini_fields_check(result,document_data,_fields_to_check,_nome_do_campo,'CTPS')

        except Exception as e:

            print(f"Erro ao chamar a API Gemini: {e}")
            if hasattr(e, 'response') and hasattr(e.response, 'prompt_feedback'):
                print(f"Prompt Feedback: {e.response.prompt_feedback}")

            result = {
                "result": "invalid",
                "details": {
                    "status": "Erro ao chamar a API do Gemini.",
                    "dados": str(e)
                }
            }

            return gemini_fields_check(result,document_data,_fields_to_check,_nome_do_campo,'CTPS')
        
# ---------------------CARTEIRA DE VACINA--------------------------------

def gemini_vacina_validator(img, document_data, _fields_to_check, _nome_do_campo):
    #set da criatividade da IA para 0
    generation_config = {
        "temperature": 0
    }

    model = genai.GenerativeModel(model_name='gemini-2.0-flash-lite', generation_config = generation_config)

    prompt = """Analise a imagem deste documento de Carteira de Vacina de uma pessoa e extraia as seguintes informações em formato JSON. 

    Se uma informação não estiver claramente visível, não existir no modelo do cartão ou estiver ilegível, use "N/A" para o valor correspondente. 

    - NOME_COMPLETO(Nome completo da pessoa)
    - DATA_NASCIMENTO (formato DD/MM/AAAA)


    Exemplo de JSON esperado (preencha com os dados da imagem):
    {
      "NOME_COMPLETO": "JOÃO DA SILVA",
      "DATA_NASCIMENTO": "01/01/1980",
 
    }

    Lembre-se que o JSON não deve ser produzido se os campos estiverem faltando.
    """

    response = model.generate_content([img, prompt])

    if response.text.strip() == "Documento Invalido!":
        return {"result": "invalid", "details": "Documento não legível ou não identifica as informações."}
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
                    result = {
                        "result": "valid",
                        "details": {
                            "status": "json extraido com sucesso",
                            "dados": dados_extraidos
                        }
                    }
                    return gemini_fields_check(result,document_data,_fields_to_check,_nome_do_campo,'Carteira de Vacina')

                except json.JSONDecodeError:
                    result = {
                        "result": "invalid",
                        "details": {
                            "status": "Erro ao decodificar o JSON.",
                            "dados": raw_text
                        }
                    }
                    return gemini_fields_check(result,document_data,_fields_to_check,_nome_do_campo,'Carteira de Vacina')
            else:
                result = {
                    "result": "invalid",
                    "details": {
                        "status": "Resultado não é um JSON.",
                        "dados": raw_text
                    }
                }
                return gemini_fields_check(result,document_data,_fields_to_check,_nome_do_campo,'Carteira de Vacina')

        except Exception as e:

            print(f"Erro ao chamar a API Gemini: {e}")
            if hasattr(e, 'response') and hasattr(e.response, 'prompt_feedback'):
                print(f"Prompt Feedback: {e.response.prompt_feedback}")

            result = {
                "result": "invalid",
                "details": {
                    "status": "Erro ao chamar a API do Gemini.",
                    "dados": str(e)
                }
            }

            return gemini_fields_check(result,document_data,_fields_to_check,_nome_do_campo,'Carteira de Vacina')
        
# ---------------------DOCUMENTO PARA COMPROVANTE DE RESIDêNCIA--------------------------------
        
def gemini_comprovante_validator(img, document_data, _fields_to_check, _nome_do_campo):
    #set da criatividade da IA para 0
    generation_config = {
        "temperature": 0
    }

    model = genai.GenerativeModel(model_name='gemini-2.0-flash-lite', generation_config = generation_config)

    prompt = """Analise a imagem deste documento de um comprovante de residência de uma pessoa e extraia as seguintes informações em formato JSON.
    Leve em consideração que esse pode ser um documento oficial de vários tipos: conta de energia, conta de água, conta de internet, entre outros.
    O importante é que seja um documento oficial que contenha o endereço e informações da pessoa. 

    Se uma informação não estiver claramente visível, não existir no modelo do cartão ou estiver ilegível, use "N/A" para o valor correspondente. 

    - NOME_COMPLETO(Nome completo da pessoa)
    - RUA DO ENDEREÇO (Nome da Rua do endereço do morador)
    - NUMERO DA RESIDENCIA (Número do prédio/ condomínio/ casa do morador)
    - CEP (Número do CEP do morador)


    Exemplo de JSON esperado (preencha com os dados da imagem):
    {
      "NOME_COMPLETO": "JOÃO DA SILVA",
      "RUA_ENDEREÇO": "RUA CONDE DOS PRADOS",
      "NUMERO_ENDEREÇO": "160",
      "CEP_ENDEREÇO": 30.720-150"
 
    }

    Lembre-se que o JSON não deve ser produzido se os campos estiverem faltando.
    """

    response = model.generate_content([img, prompt])

    if response.text.strip() == "Documento Invalido!":
        return {"result": "invalid", "details": "Documento não legível ou não identifica as informações."}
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
                    result = {
                        "result": "valid",
                        "details": {
                            "status": "json extraido com sucesso",
                            "dados": dados_extraidos
                        }
                    }
                    return gemini_fields_check(result,document_data,_fields_to_check,_nome_do_campo,'Comprovante de Residência')

                except json.JSONDecodeError:
                    result = {
                        "result": "invalid",
                        "details": {
                            "status": "Erro ao decodificar o JSON.",
                            "dados": raw_text
                        }
                    }
                    return gemini_fields_check(result,document_data,_fields_to_check,_nome_do_campo,'Comprovante de Residência')
            else:
                result = {
                    "result": "invalid",
                    "details": {
                        "status": "Resultado não é um JSON.",
                        "dados": raw_text
                    }
                }
                return gemini_fields_check(result,document_data,_fields_to_check,_nome_do_campo,'Comprovante de Residência')

        except Exception as e:

            print(f"Erro ao chamar a API Gemini: {e}")
            if hasattr(e, 'response') and hasattr(e.response, 'prompt_feedback'):
                print(f"Prompt Feedback: {e.response.prompt_feedback}")

            result = {
                "result": "invalid",
                "details": {
                    "status": "Erro ao chamar a API do Gemini.",
                    "dados": str(e)
                }
            }

            return gemini_fields_check(result,document_data,_fields_to_check,_nome_do_campo,'Comprovante de Residência')
        
# ---------------------DOCUMENTO DE CONTRACHEQUE--------------------------------
        
def gemini_contracheque_validator(img, document_data, _fields_to_check, _nome_do_campo):
    #set da criatividade da IA para 0
    generation_config = {
        "temperature": 0
    }

    model = genai.GenerativeModel(model_name='gemini-2.0-flash-lite', generation_config = generation_config)

    prompt = """Analise a imagem deste documento de um contracheque de uma pessoa e extraia as seguintes informações em formato JSON. 

    Se uma informação não estiver claramente visível, não existir no modelo do cartão ou estiver ilegível, use "N/A" para o valor correspondente. 

    - NOME_COMPLETO(Nome completo da pessoa)
    - CPF(Número de CPF presente no documento)


    Exemplo de JSON esperado (preencha com os dados da imagem):
    {
      "NOME_COMPLETO": "JOÃO DA SILVA",
      "CPF": "012.345.678-9",
    }

    Lembre-se que o JSON não deve ser produzido se os campos estiverem faltando.
    """

    response = model.generate_content([img, prompt])

    if response.text.strip() == "Documento Invalido!":
        return {"result": "invalid", "details": "Documento não legível ou não identifica as informações."}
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
                    result = {
                        "result": "valid",
                        "details": {
                            "status": "json extraido com sucesso",
                            "dados": dados_extraidos
                        }
                    }
                    return gemini_fields_check(result,document_data,_fields_to_check,_nome_do_campo,'Contracheque')

                except json.JSONDecodeError:
                    result = {
                        "result": "invalid",
                        "details": {
                            "status": "Erro ao decodificar o JSON.",
                            "dados": raw_text
                        }
                    }
                    return gemini_fields_check(result,document_data,_fields_to_check,_nome_do_campo,'Contracheque')
            else:
                result = {
                    "result": "invalid",
                    "details": {
                        "status": "Resultado não é um JSON.",
                        "dados": raw_text
                    }
                }
                return gemini_fields_check(result,document_data,_fields_to_check,_nome_do_campo,'Contracheque')

        except Exception as e:

            print(f"Erro ao chamar a API Gemini: {e}")
            if hasattr(e, 'response') and hasattr(e.response, 'prompt_feedback'):
                print(f"Prompt Feedback: {e.response.prompt_feedback}")

            result = {
                "result": "invalid",
                "details": {
                    "status": "Erro ao chamar a API do Gemini.",
                    "dados": str(e)
                }
            }

            return gemini_fields_check(result,document_data,_fields_to_check,_nome_do_campo,'Contracheque')


def gemini_fields_check(result, document_data, _fields_to_check, _nome_do_campo, doc_type):
    print("result gemini:")
    print(result)
    print("data forms:")
    print(document_data)

    # 1. Isolar e normalizar a seção 'dados' do primeiro dicionário
    dados_para_normalizar_gemini = result['details']['dados']
    dados_normalizados_gemini = normalize_recursively(
        dados_para_normalizar_gemini)

    # 2. Isolar e normalizar a seção 'form_data' do segundo dicionário
    dados_para_normalizar_form = document_data['form_data']
    dados_normalizados_form = normalize_recursively(dados_para_normalizar_form)

    # gemini conseguiu extrair os dados
    if result["result"] == "valid":

        # vamos verificar se os campos batem com o que
        # foi digitado no formulario
        valid = True
        status = ''

        fields = _fields_to_check[doc_type]  # "cnh": ["nome", "cpf"]
        for field in fields:
            nome_form = _nome_do_campo[field]["form"]
            nome_gemini = _nome_do_campo[field]["gemini"]

            print("testando campo:", field, ",nome form:",
                  nome_form, ",nome_gemini:", nome_gemini)

            # se o campo nao foi identificado pelo OCR, doc nao eh valido
            if nome_gemini not in result['details']['dados']:
                valid = False
                status = f'Campo {nome_form} não identificado pelo OCR.'
                break

                # se o campo foi identificado, mas nao bate com o digitado, tambem nao eh valido
            elif dados_normalizados_form[nome_form] != dados_normalizados_gemini[nome_gemini]:
                valid = False
                status = f'Campo {nome_form} do documento não bate com o formulário.'
                break

        print("resultado verificacao de consistencia:", valid, "status:", status)

        result["result"] = valid
        result["details"]['status'] = status

        return result


def normalize_text(text: str) -> str:
    """Remove acentos, converte para minúsculas e mantém apenas letras e números"""
    text = text.lower()
    text = unicodedata.normalize('NFD', text)
    text = ''.join(c for c in text if unicodedata.category(c)
                   != 'Mn')  # remove acentos
    # remove tudo que não for letra ou número
    text = re.sub(r'[^a-z0-9]', '', text)
    return text


def normalize_recursively(data):
    """
    Aplica recursivamente a função normalize_text a todos os valores de string
    em uma estrutura de dados (dicionário ou lista).
    """
    if isinstance(data, dict):
        # Se for um dicionário, cria um novo dicionário aplicando a função em cada valor.
        return {key: normalize_recursively(value) for key, value in data.items()}
    elif isinstance(data, list):
        # Se for uma lista, cria uma nova lista aplicando a função em cada elemento.
        return [normalize_recursively(element) for element in data]
    elif isinstance(data, str):
        # Se for uma string, aplica a normalização. Este é o nosso caso base.
        return normalize_text(data)
    else:
        # Para outros tipos de dados (int, float, bool, etc.), retorna o valor original.
        return data
