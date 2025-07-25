"""
3- ler a nova tabela em loop ate o fim dela
4- analisar a resposta
5- marcar a pontuacao de valid/invalid e o total de docs lidos.
"""

import os
import sys
import json
import time
import requests
import csv

# --- Configurações da API ---
URL = "http://127.0.0.1:8000"
VALIDATION_ENDPOINT = URL + "/validate/"
RESULT_ENDPOINT = URL + "/result/"
REQUEST_TIMEOUT = 10 # Timeout em segundos para as requisições

def send_new_analysis(img_name: str, img_ext: str, img_bytes, document_data: dict):
    """
    Envia uma nova imagem e dados para a análise da API.
    """
    files = {"image": (img_name, img_bytes, f"image/{img_ext}")}
    data = {"document_data": json.dumps(document_data)}
    
    response = requests.post(VALIDATION_ENDPOINT, files=files, data=data, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()  # Lança um erro para respostas HTTP 4xx/5xx
    return response.json()['uuid']


def get_analysis_result(request_uuid: str):
    """
    Consulta o resultado de uma análise usando o UUID da requisição.
    """
    data = json.dumps({"uuid": request_uuid})
    
    while True:
        print("Consultando o resultado...")
        response = requests.post(RESULT_ENDPOINT, data={"json_data": data}, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()

        try:
            response_json = response.json()
        except requests.exceptions.JSONDecodeError:
            print("Erro: Falha ao decodificar a resposta JSON:", response.text)
            return {"status": "error", "details": "JSON Decode Error"}

        if response_json.get('status') == 'done':
            print("Análise concluída.")
            break
        else:
            print("O trabalho ainda não está pronto:", response_json)
            time.sleep(2) # Aumentar o tempo de espera pode ser útil

    return response_json


def main(csv_input_path: str):
    """
    Função principal que lê um CSV, processa os dados e calcula o sucesso.
    """
    total_processados = 0
    sucessos = 0

    try:
        with open(csv_input_path, mode='r', newline='', encoding='utf-8') as f_entrada:
            leitor_csv = csv.reader(f_entrada, delimiter=';')
            
            # Mapeia o nome da coluna para o seu índice para tornar o código mais robusto
            cabecalho = next(leitor_csv)
            mapa_colunas = {nome_col: i for i, nome_col in enumerate(cabecalho)}

            # Itera sobre cada linha do arquivo CSV
            for linha in leitor_csv:
                tipo_arquivo = linha[mapa_colunas['TipoArquivo']].strip().upper()

                # Pula a linha se não for do tipo desejado
                if tipo_arquivo not in ('CPF', 'RG'):
                    continue
                
                total_processados += 1
                caminho_imagem = linha[mapa_colunas['Path']]
                print(f"\n--- [Processando Linha {leitor_csv.line_num-1}] ---")
                print(f"Arquivo: {caminho_imagem}")

                try:
                    # Lê o arquivo de imagem
                    nome_imagem = os.path.basename(caminho_imagem)
                    _, ext_imagem = os.path.splitext(nome_imagem)
                    ext_imagem = ext_imagem.lstrip('.')
                    
                    with open(caminho_imagem, "rb") as f:
                        bytes_imagem = f.read()

                    # Monta o dicionário de dados do documento a partir do CSV
                    document_data = {
                        "type": tipo_arquivo.lower(),
                        "form_data": {
                            "Nome Completo": linha[mapa_colunas['NomeAluno']],
                            "CPF": linha[mapa_colunas['CPFAluno']],
                            "NomeResponsavel": linha[mapa_colunas['NomeResponsavel']],
                            "CPFResponsavel": linha[mapa_colunas['CPFResponsavel']],
                            # Adicione outros campos do CSV se a sua API os utilizar
                        }
                    }

                    # Envia para análise e obtém o resultado
                    uuid_requisicao = send_new_analysis(nome_imagem, ext_imagem, bytes_imagem, document_data)
                    print(f"> UUID da requisição recebido: {uuid_requisicao}")
                    
                    resultado = get_analysis_result(uuid_requisicao)
                    print("\n> Resultado da análise:\n", json.dumps(resultado, indent=2))
                    
                    # Verifica o sucesso da validação
                    # A verificação assume que o resultado contém uma chave 'validation' -> 'cpf'/'rg' -> 'valid': True/False
                    validacao_bem_sucedida = resultado.get('validation', {}).get(tipo_arquivo.lower(), {}).get('valid', False)
                    
                    if validacao_bem_sucedida:
                        print(">> Status da Validação: SUCESSO")
                        sucessos += 1
                    else:
                        print(">> Status da Validação: FALHA")

                except FileNotFoundError:
                    print(f"ERRO: Arquivo de imagem não encontrado em '{caminho_imagem}'. Esta linha será pulada.")
                except requests.exceptions.RequestException as e:
                    print(f"ERRO de Conexão: Falha ao comunicar com a API ({e}). Esta linha será pulada.")
                except Exception as e:
                    print(f"ERRO Inesperado ao processar a linha: {e}. Esta linha será pulada.")

    except FileNotFoundError:
        print(f"ERRO FATAL: O arquivo CSV de entrada '{csv_input_path}' não foi encontrado.")
        return
    except Exception as e:
        print(f"ERRO FATAL ao processar o arquivo CSV: {e}")
        return

    # --- Relatório Final ---
    print("\n\n" + "="*30)
    print("      RELATÓRIO FINAL DE EXECUÇÃO")
    print("="*30)

    if total_processados > 0:
        taxa_sucesso = (sucessos / total_processados) * 100
        print(f"Total de documentos (CPF/RG) processados: {total_processados}")
        print(f"Validações com sucesso: {sucessos}")
        print(f"Validações com falha: {total_processados - sucessos}")
        print(f"Porcentagem de sucesso: {taxa_sucesso:.2f}%")
    else:
        print("Nenhum documento do tipo 'CPF' ou 'RG' foi encontrado no arquivo para ser processado.")
    print("="*30)


if __name__ == "__main__":
    # Verifica se o caminho do arquivo CSV foi passado como argumento na linha de comando
    if len(sys.argv) > 1:
        caminho_do_csv = sys.argv[1]
        main(caminho_do_csv)
    else:
        # Se nenhum argumento for passado, solicita ao usuário que insira o caminho
        print("Uso: python seu_script.py <caminho_para_o_arquivo.csv>")
        caminho_do_csv_input = input("Por favor, arraste ou cole o caminho para o arquivo CSV aqui e pressione Enter: ")
        if caminho_do_csv_input:
            main(caminho_do_csv_input.strip())
        else:
            print("Nenhum arquivo fornecido. Encerrando.")