import requests
import re

def consulta_cnpj(cnpj: str):
  """
  Consulta CNPJ usando a API pública do OpenCNPJ.
  Aceita CNPJ com ou sem pontuação.
  """
  cnpj = ''.join(filter(str.isdigit, cnpj))  # Remove caracteres não numéricos
  url = f"https://api.opencnpj.org/{cnpj}"

  ##########################
  # IMPORTANTE: NAO FAZER VERIFY=FALSE EM PRODUÇÃO!!
  ##########################
  response = requests.get(url, verify=False)

  if response.status_code != 200:
      print("Erro na requisição:", response.status_code)
      return None

  #print(response.content)
  data = response.json()

  return data
  
#   if data:
#     cnae_principal = data.get("cnae_principal")
#     cnaes_secundarios = data.get("cnaes_secundarios", [])

#     print("\n=== CNAE PRINCIPAL ===")
#     print(cnae_principal)

#     print("\n=== CNAEs SECUNDÁRIOS ===")
#     for cnae in cnaes_secundarios:
#         print("\t", cnae)



def verificar_cnae_industrial(cnae):
    """
    Verifica se o CNAE pertence às divisões 05 a 33 (Indústria).
    Aceita entrada como string (com ou sem formatação) ou inteiro.
    """
    # 1. Converter para string para facilitar manipulação
    cnae_str = str(cnae)
    
    # 2. Limpar a string: mantém apenas os números (remove ., /, -)
    # Exemplo: transforma '10.91-1/01' em '1091101'
    cnae_limpo = re.sub(r'\D', '', cnae_str)
    
    # 3. Validação básica: precisa ter pelo menos 2 dígitos
    if len(cnae_limpo) < 2:
        return False, "CNAE Inválido (muito curto)"
    
    # 4. Extrair a Divisão (os dois primeiros dígitos)
    divisao = int(cnae_limpo[:2])
    
    # 5. Verificar o intervalo (05 a 33 inclusos)
    if 5 <= divisao <= 33:
        return True, f"Pertence ao grupo industrial (Divisão {divisao})"
    else:
        return False, f"Não pertence (Divisão {divisao})"