import pickle
import mimetypes
from PIL import Image
from io import BytesIO
from src.core.validators.gemini import extract_fields

def main():
    with open("../dados_filtrados_v2_100.csv", "r", encoding="utf-8", errors="replace") as f:
        lines = [l.strip().split(';') for l in f.readlines()]

    result = []
    lines = lines[1:]

    for l in lines:

        path = l[1]

        try:
            # Tenta abrir a imagem
            with open(path, 'rb') as f:
                img_bytes = f.read()
        except FileNotFoundError:
            # Se não achar, avisa no console e pula para o próximo
            print(f"Arquivo não encontrado (pulando): {path}")
            continue
        except OSError as e:
            # Captura outros erros de disco/permissão
            print(f"Erro ao abrir {path}: {e}")
            continue

        mime = mimetypes.guess_type(path)
        mime_type = mime[0] or "application/octet-stream"
     # le imagem
        with open(path, 'rb') as f:
            img_bytes = f.read()
     # extrai campos
        extraido = extract_fields(BytesIO(img_bytes), mime_type,["nome","RG","data_emissao","orgao_emissor","UF"],[])
     # adiciona dados extraidos na listsa 
        result.append({'path': path, 'dados': extraido})

# salva a lista em um arquivo 
        with open('extracoes-rg.pkl', 'wb') as f:
            pickle.dump(result,f)

if __name__ == "__main__":
    main()