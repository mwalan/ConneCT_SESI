#EMPRESA DE ARRECADACAO DIRETA = 20% DE DESCONTO
#SE FOR INDUSTRIA = 20%
#SE NAO FOR INDUSTRIA = 10%

import openpyxl
import csv

def arrecadacao_direta_extrair_e_salvar_csv(caminho_entrada, caminho_saida):
    print(f"Lendo arquivo: {caminho_entrada}...")
    
    try:
        # 1. Carrega o arquivo Excel
        wb = openpyxl.load_workbook(caminho_entrada, data_only=True)
        sheet = wb.active  # Pega a primeira aba ativa
        
        # Lista que vai guardar todas as linhas para o CSV
        # Já adicionamos o cabeçalho como o primeiro item
        linhas_para_csv = [["Inicio_CNPJ", "Empresa", "Tipo", "Desconto"]]
        
        contador = 0

        # 2. Itera sobre as linhas a partir da linha 7 (onde parecem começar os dados)
        for row in sheet.iter_rows(min_row=7, values_only=True):
            
            # Mapeamento das Colunas (H, I, J, K -> Índices 7, 8, 9, 10)
            inicio_cnpj = row[7]
            empresa = row[8]
            tipo = row[9]
            desconto = row[10]

            # 3. Filtro: Verifica se é "ARRECADAÇÃO DIRETA"
            # Convertemos para string e maiúsculo para garantir que pegue variações
            if tipo and "ARRECADAÇÃO DIRETA" in str(tipo).upper():
                
                # Tratamento simples para formatar o desconto (opcional)
                # Se for porcentagem (0.2), o Excel salva como float.
                if isinstance(desconto, (int, float)):
                    desconto = f"{desconto * 100:.0f}%"

                linhas_para_csv.append([inicio_cnpj, empresa, tipo, desconto])
                contador += 1

        # 4. Salva no arquivo CSV
        # encoding='utf-8-sig' é CRUCIAL para acentos (ç, ã, é) aparecerem certo no Excel
        # delimiter=';' é o padrão brasileiro. Se usar vírgula, o Excel pode bagunçar as colunas.
        with open(caminho_saida, mode='w', newline='', encoding='utf-8-sig') as arquivo_csv:
            escritor = csv.writer(arquivo_csv, delimiter=';')
            escritor.writerows(linhas_para_csv)

        print(f"---------------------------------------------------")
        print(f"Sucesso! Arquivo gerado: {caminho_saida}")
        print(f"Foram extraídos {contador} registros de Arrecadação Direta.")
        print(f"---------------------------------------------------")

    except FileNotFoundError:
        print(f"Erro: O arquivo '{caminho_entrada}' não foi encontrado.")
    except PermissionError:
        print(f"Erro: Permissão negada. Verifique se o arquivo '{caminho_saida}' já está aberto.")
    except Exception as e:
        print(f"Ocorreu um erro inesperado: {e}")

def associadas_a_sindicatos_extrair_e_salvar_csv(caminho_entrada, caminho_saida):
    print(f"Lendo arquivo: {caminho_entrada}...")
    
    try:
        # 1. Carrega o arquivo Excel
        wb = openpyxl.load_workbook(caminho_entrada, data_only=True)
        sheet = wb.active  # Pega a primeira aba ativa
        
        # Lista que vai guardar todas as linhas para o CSV
        # Já adicionamos o cabeçalho como o primeiro item
        linhas_para_csv = [["Inicio_CNPJ", "Empresa", "Tipo", "Desconto"]]
        
        contador = 0

        # 2. Itera sobre as linhas a partir da linha 7 (onde parecem começar os dados)
        for row in sheet.iter_rows(min_row=7, values_only=True):
            
            # Mapeamento das Colunas (H, I, J, K -> Índices 7, 8, 9, 10)
            cnpj = row[1]
            empresa = row[2]
            sindicato = row[3]
            

            # 3. Filtro: Verifica se é "ARRECADAÇÃO DIRETA"
            # Convertemos para string e maiúsculo para garantir que pegue variações
            #if sindicato and "ARRECADAÇÃO DIRETA" in str(sindicato).upper():
                
                # Tratamento simples para formatar o desconto (opcional)
                # Se for porcentagem (0.2), o Excel salva como float.
                #if isinstance(desconto, (int, float)):
                 #   desconto = f"{desconto * 100:.0f}%"

            linhas_para_csv.append([cnpj, empresa, sindicato])
            contador += 1

        # 4. Salva no arquivo CSV
        # encoding='utf-8-sig' é CRUCIAL para acentos (ç, ã, é) aparecerem certo no Excel
        # delimiter=';' é o padrão brasileiro. Se usar vírgula, o Excel pode bagunçar as colunas.
        with open(caminho_saida, mode='w', newline='', encoding='utf-8-sig') as arquivo_csv:
            escritor = csv.writer(arquivo_csv, delimiter=';')
            escritor.writerows(linhas_para_csv)

        print(f"---------------------------------------------------")
        print(f"Sucesso! Arquivo gerado: {caminho_saida}")
        print(f"Foram extraídos {contador} registros de Arrecadação Direta.")
        print(f"---------------------------------------------------")

    except FileNotFoundError:
        print(f"Erro: O arquivo '{caminho_entrada}' não foi encontrado.")
    except PermissionError:
        print(f"Erro: Permissão negada. Verifique se o arquivo '{caminho_saida}' já está aberto.")
    except Exception as e:
        print(f"Ocorreu um erro inesperado: {e}")

# --- Configuração e Execução ---

# Nome do seu arquivo de entrada (Excel)
ARQUIVO_ENTRADA = 'DESCONTOS_ASSOCIADOS_E_CONVENIADOS.xlsx'

# Nome do arquivo de saída (CSV)
ARQUIVO_SAIDA = 'Relatorio_Arrecadacao_Direta.csv'

ARQUIVO_SAIDA_2 = 'Relatorio_Associados_a_Sindicato.csv'

# Executa a função
#arrecadacao_direta_extrair_e_salvar_csv(ARQUIVO_ENTRADA, ARQUIVO_SAIDA)
associadas_a_sindicatos_extrair_e_salvar_csv(ARQUIVO_ENTRADA, ARQUIVO_SAIDA_2)
