import google.generativeai as genai
from PIL import Image
import os
import json

genai.configure(api_key="AIzaSyDJdeCB1Sop1WFRT2oLdyjHJ3omWX7306M")

def validar_cnh(caminho_imagem_cnh: str, tipo_doc):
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
    Aja como um especialista em análise visual de documentos brasileiros. Estou enviando a imagem de um documento.

    Sua tarefa é analisar rigorosamente a imagem e comparar seu layout, campos, tipografia, logotipos e elementos de 
    segurança visíveis com o padrão oficial conhecido para este tipo de documento. Não extraia, armazene ou valide os 
    dados pessoais contidos no documento (nomes, números, etc.). Sua análise deve ser puramente estrutural e visual.

    Siga esta checklist de análise:

    1 - Layout Geral: A posição da foto 3x4, da assinatura, dos dados biográficos e de outros elementos corresponde ao modelo oficial?
    2 - Campos Obrigatórios: Todos os campos esperados para este tipo de documento estão presentes? (Ex: 'Filiação', 'Naturalidade', 'CPF', 'Data de Emissão').
    3 - Tipografia: As fontes utilizadas nos textos e números são consistentes com as usadas oficialmente pelo órgão emissor?
    4 - Logotipos e Brasões: O brasão da República, o logotipo do órgão emissor (SENATRAN, Secretaria de Segurança Pública do Estado, etc.) estão corretos, nítidos
    e na posição esperada?
    5 - Elementos de Fundo e Segurança Visível: A imagem de fundo (fundo numismático, mapas, etc.), se houver, corresponde ao padrão? Há indícios visíveis de QR Code
    (para documentos mais recentes) e sua posição está correta?

    Após sua análise, forneça um resumo conciso com uma das duas conclusões:

    PADRÃO COMPATÍVEL: Se o documento parece seguir todas as diretrizes visuais do modelo oficial.
    INCONSISTÊNCIAS ENCONTRADAS: Se você identificar uma ou mais divergências.

    Se encontrar inconsistências, liste objetivamente quais foram os pontos de falha (ex: 'Tipografia do campo NOME parece incorreta', 'Posição do QR Code divergente
    do modelo padrão', 'Brasão do estado está borrado ou parece ser de baixa qualidade').

    tipo de documento a ser analisado: 
    """
    prompt = prompt + tipo_doc
    # print("Texto Validacao: ",model.count_tokens(prompt))

    response = model.generate_content([prompt,img])

    # print((response.text))

    if "INCONSISTÊNCIAS ENCONTRADAS" in response.text.strip():  #response.text sempre vem com um \n no final, solucao: .strip()
        print("documento fora do padrao esperado, possivelmente eh uma fraude")
        return False
    else:
        print("documento segue o padrao esperado")
        return True





#------------------------------------------------------------------------------------------------
if __name__ == "__main__":
    caminho_da_imagem = "data/docs-web/cpf/cartao_azul_cpf.png"
    tipo_doc = input("Digite o tipo de Doc: ")

    if not os.path.exists(caminho_da_imagem):
        print(f"Arquivo de imagem de exemplo '{caminho_da_imagem}' não encontrado.")
        print("Por favor, adicione uma imagem de CPF com este nome no diretório do script,")
        print("ou altere a variável 'caminho_da_imagem' para o caminho correto.")
    else:
        resultado = validar_cnh(caminho_da_imagem, tipo_doc)
        # if resultado:
        #     if isinstance(resultado, dict):
        #             print("\n--- DADOS ESTRUTURADOS ---")
        #             for chave, valor in resultado.items():
        #                 print(f"{chave}: {valor}")
        #     else:
        #         print("\n--- TEXTO BRUTO RETORNADO ---")
        #         print(resultado)
        # else:
        #     print("O documento enviado nao eh um RG, tente novamente com um documento valido!")