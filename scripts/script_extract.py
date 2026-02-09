import pickle
import mimetypes
import time
from io import BytesIO
# A exceção padrão do Gemini/Google Cloud. Se der erro de importação aqui,
# certifique-se de ter o pacote google-api-core instalado.
from google.api_core.exceptions import ResourceExhausted

from src.core.validators.gemini import extract_fields
from src.core.validator import _fields_to_check


def main():
    # Adicionado tratamento de erro na abertura do CSV
    try:
        with open("../dados_filtrados_v2_historico_100.csv", "r", encoding="utf-8", errors="replace") as f:
            lines = [l.strip().split(';') for l in f.readlines()]
    except FileNotFoundError:
        print("Arquivo CSV  não encontrado.")
        return

    result = []
    # Pula o cabeçalho
    lines = lines[1:]

    for l in lines:
        # Proteção caso a linha do CSV esteja mal formatada/vazia
        if len(l) < 2:
            continue

        path = l[1]
        print(path)
        img_bytes = None

        # 1. Tenta ler o arquivo (unificado para evitar abrir duas vezes)
        try:

            with open(path, 'rb') as f:
                img_bytes = f.read()
        except FileNotFoundError:
            print(f"Arquivo não encontrado (pulando): {path}")
            continue
        except OSError as e:
            print(f"Erro ao abrir {path}: {e}")
            continue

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
                    _fields_to_check["Historico"],
                    []
                )
                # Se der certo, sai do loop de retry imediatamente
                break
           
            except ResourceExhausted:
                # Se for a última tentativa, não faz sleep, apenas deixa falhar/logar
                if attempt < max_retries - 1:
                    print(f"Quota excedida (429) em {path}. Tentativa {attempt + 1}/{max_retries}. Aguardando 1s...")
                    time.sleep(1)
                else:
                    print(f"ERRO: Falha após {max_retries} tentativas devido a ResourceExhausted em {path}.")
           
            except Exception as e:
                # Captura outros erros genéricos da extração e para de tentar esse arquivo
                print(f"Erro genérico na extração de {path}: {e}")
                break

        # 3. Se a extração foi bem sucedida, salva
        if extraido:
            result.append({'path': path, 'dados': extraido})
           
            # Salva a cada iteração (como no original) para garantir progresso
            # Nota: 'wb' sobrescreve o arquivo a cada loop. Se a lista 'result' cresce, tudo bem.
            with open('extracoes-historico.pkl', 'wb') as f:
                pickle.dump(result, f)

if __name__ == "__main__":
    main()