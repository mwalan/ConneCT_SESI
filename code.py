'''
from typing import List

def extract_fields(fields: List[str], contraints: List[str]):
  prompt = f"""
    Extract the following fields from the image and return as a json.
    Use the field name as the key in the json. Answer in Brazilian portuguese.
    Fields: {fields}
    Se o doc não obedecer a lista de restrições abaixo, responda 'ILEGIVEL'.
    {contraints}
  """

  print(prompt)

if doc == 'rg':
  fields = extract_fields(['nome_completo', 'rg', 'data_de_nascimento'],
                          contraints=['o documento deve possuir foto',
                                      'deve ser um documento com tais caracteristicas',
                                      'os textos do documento devem ser legiveis'])
  return valida_rg(fields)

elif doc == 'comprovante residencia':
  extract_fields(['nome_completo', 'rua', 'bairro', 'cidade'])
  return valida_comprovante_de_residencia(fields)
'''