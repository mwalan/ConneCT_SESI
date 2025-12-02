
import pickle
import mimetypes
import time
from io import BytesIO
# A exceção padrão do Gemini/Google Cloud. Se der erro de importação aqui,
# certifique-se de ter o pacote google-api-core instalado.
from google.api_core.exceptions import ResourceExhausted

from src.core.validators.gemini import extract_fields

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


def verifica_associado(cnpj):
  ...


def verifica_cindes(nome):
  ...


def main():
  path = 'bla.png'

  result = get_organization_info_with_gen_ai(path)

  if result is not None:
    cnpj = result['cnpj']
    nome = result['nome fantasia']

    eh_associado = verifica_associado(cnpj)
    eh_cindes = verifica_cindes(nome)

    print('eh_associado:', eh_associado)
    print('eh_cindes:', eh_cindes)


if __name__ == "__main__":
  main()
