import os
import subprocess
import json
import sys

def analisar_resultados(caminho_programa, diretorio_documentos):
    """
    Executa um programa externo para cada arquivo em um diretório e analisa os resultados.

    Args:
        caminho_programa (list or str): O comando para o programa a ser executado.
        diretorio_documentos (str): O caminho para o diretório com os documentos.
    """
    # Verifica se o diretório de documentos existe
    if not os.path.isdir(diretorio_documentos):
        print(f"\nErro: O diretório '{diretorio_documentos}' não foi encontrado ou não é um diretório.")
        return

    # Lista apenas os arquivos no diretório, ignorando subdiretórios
    try:
        nomes_arquivos = [f for f in os.listdir(diretorio_documentos) 
                          if os.path.isfile(os.path.join(diretorio_documentos, f))]
    except OSError as e:
        print(f"Erro ao ler o diretório '{diretorio_documentos}': {e}")
        return

    total_de_arquivos = len(nomes_arquivos)

    if total_de_arquivos == 0:
        print(f"Nenhum arquivo encontrado em '{diretorio_documentos}'.")
        return

    # Contadores
    contagem_validos = 0
    contagem_invalidos = 0
    contagem_erros_saida = 0

    print(f"\nIniciando processamento de {total_de_arquivos} arquivo(s)...")
    print("-" * 30)

    for i, nome_arquivo in enumerate(nomes_arquivos):
        caminho_completo_arquivo = os.path.join(diretorio_documentos, nome_arquivo)
        print(f"[{i + 1}/{total_de_arquivos}] Processando: {nome_arquivo}...")

        try:
            # Constrói o comando a ser executado. O caminho do programa já pode ser uma lista.
            # Adiciona o caminho do arquivo como o próximo argumento.
            comando = caminho_programa + [caminho_completo_arquivo]

            resultado = subprocess.run(
                comando,
                capture_output=True, # Captura a saída padrão e de erro. [3]
                text=True,           # Decodifica a saída como texto. [1]
                check=True           # Lança uma exceção se o programa retornar um erro. [4]
            )
            
            # Tenta analisar a saída JSON
            try:
                dados_saida = json.loads(resultado.stdout)
                status = dados_saida.get("result")

                if status == "valid":
                    contagem_validos += 1
                    print("  -> Resultado: Válido")
                elif status == "invalid":
                    contagem_invalidos += 1
                    print("  -> Resultado: Inválido")
                else:
                    contagem_erros_saida += 1
                    print(f"  -> Resultado: Chave 'result' com valor inesperado: '{status}'")

            except json.JSONDecodeError:
                contagem_erros_saida += 1
                print("  -> Erro: A saída do programa não é um JSON válido.")
                print(f"     Saída recebida: {resultado.stdout.strip()}")

            except (KeyError, AttributeError):
                contagem_erros_saida += 1
                print("  -> Erro: A saída JSON não contém a chave 'result' ou tem formato inesperado.")

        except FileNotFoundError:
            # O erro é capturado aqui se o programa (ex: 'python' ou o executável) não for encontrado. [2]
            print(f"\nERRO FATAL: O programa '{comando[0]}' não foi encontrado.")
            print("Verifique se ele está instalado e no PATH do sistema, ou se o caminho está correto.")
            return # Encerra a execução do script
            
        except subprocess.CalledProcessError as e:
            contagem_erros_saida += 1
            print(f"  -> Erro: O programa falhou ao processar o arquivo (código de saída {e.returncode}).")
            print(f"     Erro reportado: {e.stderr.strip()}")

    # Relatório Final
    print("\n" + "=" * 30)
    print("      RELATÓRIO FINAL")
    print("=" * 30)
    print(f"Total de arquivos processados: {total_de_arquivos}")
    print(f"Resultados Válidos: {contagem_validos}")
    print(f"Resultados Inválidos: {contagem_invalidos}")
    print(f"Execuções com erro ou saída malformada: {contagem_erros_saida}")
    print("-" * 30)

    # Cálculo das porcentagens, evitando divisão por zero
    if total_de_arquivos > 0:
        percent_validos = (contagem_validos / total_de_arquivos) * 100
        percent_invalidos = (contagem_invalidos / total_de_arquivos) * 100
        print(f"Porcentagem de Válidos: {percent_validos:.2f}%")
        print(f"Porcentagem de Inválidos: {percent_invalidos:.2f}%")
    print("=" * 30)


if __name__ == "__main__":
    print("--- Analisador de Saída de Programa ---")
    print("Este script executa um programa para cada arquivo em um diretório e analisa os resultados.\n")

    # Solicita o caminho do programa ao usuário
    caminho_programa_input = input(">> Por favor, insira o caminho para o seu programa (ex: meu_programa.py ou C:\\Apps\\meu_app.exe): ")

    # Solicita o caminho do diretório ao usuário
    diretorio_docs_input = input(">> Agora, insira o caminho para o diretório com os documentos (ex: meus_documentos ou C:\\Dados\\docs): ")

    # Monta o comando final, tratando scripts Python de forma especial
    # para garantir que sejam executados com o interpretador correto. [5, 6]
    comando_final = []
    if caminho_programa_input.endswith('.py'):
        # sys.executable é o caminho para o interpretador Python que está rodando este script.
        comando_final = [sys.executable, caminho_programa_input]
    else:
        # Para executáveis ou outros tipos de script, usa o caminho diretamente.
        comando_final = [caminho_programa_input]

    # Chama a função principal com os caminhos fornecidos pelo usuário
    analisar_resultados(comando_final, diretorio_docs_input)