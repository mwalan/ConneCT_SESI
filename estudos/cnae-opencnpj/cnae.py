import requests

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

  print(response.content)
  data = response.json()
  return data

def extrair_cnae(data):



  return cnae_principal, cnaes_secundarios


cnpj = "33.592.510/0160-77"

dados = consulta_cnpj(cnpj)

print("Resultado:")
print(dados)

if dados:
  cnae_principal = dados.get("cnae_principal")
  cnaes_secundarios = dados.get("cnaes_secundarios", [])

  print("\n=== CNAE PRINCIPAL ===")
  print(cnae_principal)

  print("\n=== CNAEs SECUNDÁRIOS ===")
  for cnae in cnaes_secundarios:
      print("\t", cnae)
