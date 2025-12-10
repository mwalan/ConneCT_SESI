
import pickle
import mimetypes
import time
from io import BytesIO
# A exceção padrão do Gemini/Google Cloud. Se der erro de importação aqui,
# certifique-se de ter o pacote google-api-core instalado.
from google.api_core.exceptions import ResourceExhausted
from cnpj import VerificadorEmpresas
import cnpj2 as cnpj2
import cnae as cnae

#from src.core.validators.gemini import extract_fields

def get_organization_info_with_gen_ai(path):
  img_bytes = None

  # 1. Tenta ler o arquivo (unificado para evitar abrir duas vezes)
  try:

      with open(path, 'rb') as f:
          img_bytes = f.read()
  except FileNotFoundError:
      print(f"Arquivo não encontrado (pulando): {path}")
      return None
  except OSError as e:
      print(f"Erro ao abrir {path}: {e}")
      return None

  mime = mimetypes.guess_type(path)
  mime_type = mime[0] or "application/octet-stream"

  # 2. Lógica de Retry para o erro 429 (ResourceExhausted)
  extraido = None
  max_retries = 10

  for attempt in range(max_retries):
    try:
        # Tenta extrair
        extraido = extract_fields(
            BytesIO(img_bytes),
            mime_type,
            ["nome_pessoa", "razão social", 'cpnj', 'nome fantasia', 'eh_dono(sim ou não)'],
            []
        )
        # Se der certo, sai do loop de retry imediatamente
        return extraido

    except ResourceExhausted:
        # Se for a última tentativa, não faz sleep, apenas deixa falhar/logar
        if attempt < max_retries - 1:
            print(f"Quota excedida (429) em {path}. Tentativa {attempt + 1}/{max_retries}. Aguardando 1s...")
            time.sleep(1)
        else:
            return None

    except Exception as e:
        # Captura outros erros genéricos da extração e para de tentar esse arquivo
        print(f"Erro genérico na extração de {path}: {e}")
        return None
  return None

def processar_txt_limpo(input_file):
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            conteudo = f.read()
    except FileNotFoundError:
        print(f"Erro: O arquivo '{input_file}' não foi encontrado.")
        return []

    # 1. Separa os blocos. 
    # Como o arquivo tem uma linha em branco entre cada registro, 
    # usamos '\n\n' (duas quebras de linha) como separador.
    blocos = conteudo.strip().split('\n\n')

    dados_estruturados = []

    for bloco in blocos:
        # Remove espaços extras nas pontas e divide o bloco em linhas
        linhas = bloco.strip().split('\n')

        # Garante que o bloco tem pelo menos 3 linhas (Path, Razão, CNPJ)
        if len(linhas) >= 3:
            item = {
                'path': linhas[0].strip(),
                'razao_social': linhas[1].strip(),
                'cnpj': linhas[2].strip()
            }
            dados_estruturados.append(item)

    return dados_estruturados


def main():
  #path = 'bla.png'

  #result = get_organization_info_with_gen_ai(path)
  result = processar_txt_limpo('cnpj.txt')


  option = True #True = armazena os dados das planilhas em memoria False = precisa carregar
      # a planilha toda vez que chamar a funcao

  ARQUIVO_DESCONTOS = 'DESCONTOS_ASSOCIADOS_E_CONVENIADOS.xlsx' 
  ARQUIVO_CINDES = 'Empresas Cindes.csv'
      
  if option:

    sistema = VerificadorEmpresas(ARQUIVO_DESCONTOS, ARQUIVO_CINDES)
    result = processar_txt_limpo('cnpj.txt')
    for i in result:
      if i is not None:
        cnpj = i['cnpj']
        nome = i['razao_social']
        data = cnae.consulta_cnpj(cnpj)
        if data:
            cnae_principal = data.get("cnae_principal")
            cnaes_secundarios = data.get("cnaes_secundarios", [])
            is_cnae_industrial = cnae.verificar_cnae_industrial(cnae_principal)
            is_cnae_industrial_secundarios = [cnae.verificar_cnae_industrial(cnae) for cnae in cnaes_secundarios]
            if is_cnae_industrial:
                eh_associado = sistema.verificar_associado_sindicato(cnpj)
            elif any(is_cnae_industrial_secundarios):
                eh_associado = sistema.verificar_associado_sindicato(cnpj)
            
            if eh_associado:
                desconto = '20%'
            else:
                desconto = '10%'
        else:
            eh_associado = sistema.verificar_associado_sindicato(cnpj)
            if eh_associado:
                desconto = '10%'
            else:
                desconto = '0%'
        
        eh_cindes = sistema.verificar_cindes(nome)
        if eh_cindes:
            desconto = '20%'

        print('DESCONTO = ' + desconto)

        #eh_arrecadacao_direta = sistema.verificar_arrecadacao_direta(cnpj)

        
    else:
        result = processar_txt_limpo('cnpj.txt')
        for i in result:
            if i is not None:
                cnpj = i['cnpj']
                nome = i['razao_social']
                data = cnae.consulta_cnpj(cnpj)
                if data:
                    cnae_principal = data.get("cnae_principal")
                    cnaes_secundarios = data.get("cnaes_secundarios", [])
                    is_cnae_industrial = cnae.verificar_cnae_industrial(cnae_principal)
                    is_cnae_industrial_secundarios = [cnae.verificar_cnae_industrial(cnae) for cnae in cnaes_secundarios]
                    if is_cnae_industrial:
                        eh_associado = sistema.verificar_associado_sindicato(cnpj)
                    elif any(is_cnae_industrial_secundarios):
                        eh_associado = sistema.verificar_associado_sindicato(cnpj)
                    
                    if eh_associado:
                        desconto = '20%'
                    else:
                        desconto = '10%'
                else:
                    eh_associado = sistema.verificar_associado_sindicato(cnpj)
                    if eh_associado:
                        desconto = '10%'
                    else:
                        desconto = '0%'
                
                eh_cindes = sistema.verificar_cindes(nome)
                if eh_cindes:
                    desconto = '20%'

                print('DESCONTO = ' + desconto)
    #   eh_cindes = cnpj2.verificar_se_esta_no_cindes(nome, ARQUIVO_CINDES)
    #   eh_associado = cnpj2.verificar_se_eh_associado(cnpj, ARQUIVO_DESCONTOS)
    #   eh_arrecadacao_direta = cnpj2.verificar_se_eh_arrecadacao_direta(cnpj, ARQUIVO_DESCONTOS)

      

    #   print('eh_associado:', eh_associado)
    #   print('eh_cindes:', eh_cindes)
    #   print('eh_arrecadacao_direta:', eh_arrecadacao_direta)



if __name__ == "__main__":
  main()
