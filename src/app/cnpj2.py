import openpyxl
import csv
import re
import unicodedata

# --- FUNÇÕES AUXILIARES (AJUDANTES) ---

def limpar_cnpj(cnpj):
    """Remove tudo que não for número."""
    if not cnpj: return ""
    return re.sub(r'\D', '', str(cnpj))

def normalizar_nome(nome):
    """Remove acentos, espaços extras e coloca em maiúsculo."""
    if not nome: return ""
    nfkd = unicodedata.normalize('NFKD', str(nome))
    texto_sem_acento = u"".join([c for c in nfkd if not unicodedata.combining(c)])
    return texto_sem_acento.upper().strip()

# --- FUNÇÕES DE VERIFICAÇÃO ---

def verificar_se_eh_arrecadacao_direta(cnpj_alvo, caminho_excel):
    """
    Abre o Excel e verifica se o CNPJ (raiz) consta como Arrecadação Direta.
    """
    cnpj_limpo = limpar_cnpj(cnpj_alvo)
    raiz_alvo = cnpj_limpo[:8] # 8 primeiros dígitos
    
    if not raiz_alvo: return False

    try:
        # Abre o arquivo (dentro da função, conforme pedido)
        wb = openpyxl.load_workbook(caminho_excel, data_only=True)
        sheet = wb.active
        
        # Itera a partir da linha 7
        for row in sheet.iter_rows(min_row=7, values_only=True):
            # Coluna H (índice 7) = Início CNPJ
            # Coluna J (índice 9) = Tipo
            inicio_cnpj_planilha = row[7]
            tipo = row[9]
            
            # Verifica se é o tipo certo
            if tipo and "ARRECADAÇÃO DIRETA" in str(tipo).upper():
                if inicio_cnpj_planilha:
                    raiz_planilha = limpar_cnpj(inicio_cnpj_planilha)[:8]
                    
                    # Se as raízes baterem, achamos!
                    if raiz_planilha == raiz_alvo:
                        return True
        
        return False # Percorreu tudo e não achou

    except Exception as e:
        print(f"Erro ao ler Excel na verificação de Arrecadação: {e}")
        return False

def verificar_se_eh_associado(cnpj_alvo, caminho_excel):
    """
    Abre o Excel e verifica se o CNPJ consta na lista de Associados.
    """
    cnpj_limpo = limpar_cnpj(cnpj_alvo)
    
    if not cnpj_limpo: return False

    try:
        wb = openpyxl.load_workbook(caminho_excel, data_only=True)
        sheet = wb.active
        
        for row in sheet.iter_rows(min_row=7, values_only=True):
            # Coluna B (índice 1) = CNPJ completo
            cnpj_planilha = row[1]
            
            if cnpj_planilha:
                cnpj_planilha_limpo = limpar_cnpj(cnpj_planilha)
                
                # Compara CNPJ completo
                if cnpj_planilha_limpo == cnpj_limpo:
                    return True
                    
        return False

    except Exception as e:
        print(f"Erro ao ler Excel na verificação de Associado: {e}")
        return False

def verificar_se_esta_no_cindes(nome_empresa, caminho_csv):
    """
    Abre o CSV do CINDES (com tratamento de erro de acento) e busca o nome.
    """
    nome_alvo = normalizar_nome(nome_empresa)
    if not nome_alvo: return False

    # Lista de tentativas de codificação para evitar erro de leitura
    encodings = ['utf-8-sig', 'latin-1', 'cp1252']

    for encoding in encodings:
        try:
            with open(caminho_csv, mode='r', encoding=encoding) as f:
                reader = csv.DictReader(f, delimiter=';')
                
                for row in reader:
                    # Tenta pegar o nome em várias possibilidades de coluna
                    nome_csv = row.get('EMPRESA - RAZÃO SOCIAL') or row.get('Empresa') or row.get('Nome')
                    
                    if nome_csv:
                        nome_csv_norm = normalizar_nome(nome_csv)
                        
                        # Verifica se é igual OU se o nome alvo está contido no nome do CSV
                        if nome_alvo == nome_csv_norm or nome_alvo in nome_csv_norm:
                            return True
            
            # Se leu o arquivo todo com esse encoding e não deu erro técnico, 
            # mas não achou o nome, retorna False e para de tentar outros encodings.
            return False 

        except UnicodeDecodeError:
            continue # Tenta o próximo encoding
        except FileNotFoundError:
            print(f"Erro: Arquivo CSV '{caminho_csv}' não encontrado.")
            return False
        except Exception as e:
            print(f"Erro genérico no CSV: {e}")
            return False
            
    return False

# ==========================================
# ÁREA DE EXECUÇÃO E TESTES
# ==========================================

# # 1. Defina os arquivos
# ARQUIVO_EXCEL = 'DESCONTOS_ASSOCIADOS_E_CONVENIADOS.xlsx'
# ARQUIVO_CSV_CINDES = 'Empresas Cindes.csv'

# # 2. Dados para teste (Substitua pelos dados reais que quer checar)
# cnpj_teste = "28.410.348/0001-76" 
# nome_teste = "ACTION - ASSOCIAÇÃO CAPIXABA DE TECNOLOGIA"

# print("--- INICIANDO VERIFICAÇÕES ---")

# # Chamada 1: Arrecadação Direta
# print(f"\n1. Verificando Arrecadação Direta para {cnpj_teste}...")
# if verificar_se_eh_arrecadacao_direta(cnpj_teste, ARQUIVO_EXCEL):
#     print(">>> RESULTADO: SIM, é Arrecadação Direta.")
# else:
#     print(">>> RESULTADO: NÃO consta em Arrecadação Direta.")

# # Chamada 2: Associado
# print(f"\n2. Verificando Associado Sindicato para {cnpj_teste}...")
# if verificar_se_eh_associado(cnpj_teste, ARQUIVO_EXCEL):
#     print(">>> RESULTADO: SIM, é Associado.")
# else:
#     print(">>> RESULTADO: NÃO consta como Associado.")

# # Chamada 3: CINDES
# print(f"\n3. Verificando CINDES para '{nome_teste}'...")
# if verificar_se_esta_no_cindes(nome_teste, ARQUIVO_CSV_CINDES):
#     print(">>> RESULTADO: SIM, está no CINDES.")
# else:
#     print(">>> RESULTADO: NÃO está no CINDES.")