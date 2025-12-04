import openpyxl
import csv
import re
import unicodedata

class VerificadorEmpresas:
    def __init__(self, caminho_excel_descontos, caminho_csv_cindes):
        self.arrecadacao_direta_roots = set() 
        self.associados_cnpjs = set()         
        self.cindes_nomes = set()             
        
        self._carregar_planilha_descontos(caminho_excel_descontos)
        self._carregar_planilha_cindes(caminho_csv_cindes)

    def _limpar_cnpj(self, cnpj):
        if not cnpj: return ""
        return re.sub(r'\D', '', str(cnpj))

    def _normalizar_nome(self, nome):
        if not nome: return ""
        nfkd = unicodedata.normalize('NFKD', str(nome))
        texto_sem_acento = u"".join([c for c in nfkd if not unicodedata.combining(c)])
        return texto_sem_acento.upper().strip()

    def _carregar_planilha_descontos(self, caminho):
        print(f"Carregando planilha de descontos: {caminho}...")
        try:
            wb = openpyxl.load_workbook(caminho, data_only=True)
            sheet = wb.active 
            
            for row in sheet.iter_rows(min_row=7, values_only=True):
                # Carregar Associados (Coluna B -> índice 1)
                cnpj_associado = row[1]
                if cnpj_associado:
                    cnpj_limpo = self._limpar_cnpj(cnpj_associado)
                    if len(cnpj_limpo) >= 14:
                        self.associados_cnpjs.add(cnpj_limpo)

                # Carregar Arrecadação Direta (Coluna H -> 7, J -> 9)
                inicio_cnpj = row[7]
                tipo = row[9]
                
                if tipo and "ARRECADAÇÃO DIRETA" in str(tipo).upper():
                    if inicio_cnpj:
                        root = self._limpar_cnpj(inicio_cnpj)[:8]
                        if root:
                            self.arrecadacao_direta_roots.add(root)
                            
        except FileNotFoundError:
            print(f"ERRO: Arquivo '{caminho}' não encontrado.")
        except Exception as e:
            print(f"ERRO ao ler Excel: {e}")

    def _carregar_planilha_cindes(self, caminho):
        print(f"Carregando planilha CINDES: {caminho}...")
        
        # Lista de tentativas de codificação (Encoding)
        # 1. utf-8-sig: Padrão moderno mundial
        # 2. latin-1: Padrão do Excel no Windows Brasil (Resolve seu erro)
        # 3. cp1252: Variação do Windows
        encodings = ['utf-8-sig', 'latin-1', 'cp1252']
        
        sucesso = False

        for encoding in encodings:
            try:
                with open(caminho, mode='r', encoding=encoding) as f:
                    reader = csv.DictReader(f, delimiter=';')
                    
                    # Forçamos a leitura aqui para garantir que o encoding funciona
                    rows = list(reader) 
                    
                    if not rows:
                        print(f"Aviso: Arquivo CINDES vazio ou ilegível com {encoding}.")
                        continue

                    for row in rows:
                        # Tenta encontrar a coluna correta do nome
                        nome = row.get('EMPRESA - RAZÃO SOCIAL') or row.get('Empresa') or row.get('Nome')
                        
                        if nome:
                            self.cindes_nomes.add(self._normalizar_nome(nome))
                    
                    print(f" -> Sucesso lendo CINDES com codificação: {encoding}")
                    sucesso = True
                    break # Se funcionou, para o loop
            
            except UnicodeDecodeError:
                continue # Tenta o próximo da lista
            except FileNotFoundError:
                print(f"ERRO CRÍTICO: Arquivo '{caminho}' não encontrado.")
                return
            except Exception as e:
                print(f"Erro genérico tentando ler Cindes: {e}")
                continue

        if not sucesso:
            print("FALHA: Não foi possível ler o arquivo CINDES com nenhum formato conhecido.")

    def verificar_arrecadacao_direta(self, cnpj):
        cnpj_limpo = self._limpar_cnpj(cnpj)
        raiz_cnpj = cnpj_limpo[:8]
        return raiz_cnpj in self.arrecadacao_direta_roots

    def verificar_associado_sindicato(self, cnpj):
        cnpj_limpo = self._limpar_cnpj(cnpj)
        return cnpj_limpo in self.associados_cnpjs

    def verificar_cindes(self, nome_empresa):
        if not nome_empresa: return False
        
        nome_buscado = self._normalizar_nome(nome_empresa)
        
        # 1. Tentativa Exata
        if nome_buscado in self.cindes_nomes:
            return True
            
        # 2. Tentativa Parcial (Contém)
        # Útil se na planilha estiver "ACTION LTDA" e você buscar só "ACTION"
        for nome_cindes in self.cindes_nomes:
            if nome_buscado in nome_cindes: 
                return True
                
        return False

# ==========================================
# EXECUÇÃO
# ==========================================

ARQUIVO_DESCONTOS = 'DESCONTOS_ASSOCIADOS_E_CONVENIADOS.xlsx' 
ARQUIVO_CINDES = 'Empresas Cindes.csv'


sistema = VerificadorEmpresas(ARQUIVO_DESCONTOS, ARQUIVO_CINDES)


# --- TESTES ---

# Teste 1: Action (Deve dar SIM agora no Cindes)
# nome_teste = "ACTION - ASSOCIAÇÃO CAPIXABA DE TECNOLOGIA"
# res_cindes = sistema.verificar_cindes(nome_teste)   
# print(f"Empresa: {nome_teste}")
# print(f" -> Está no CINDES? {'SIM' if res_cindes else 'NÃO'}")
# print("-" * 30)

# # Teste 2: CNPJ da Planilha (Deve dar Arrecadação ou Sindicato)
# cnpj_teste = "28.410.348/0001-76"
# res_arr = sistema.verificar_arrecadacao_direta(cnpj_teste)
# res_soc = sistema.verificar_associado_sindicato(cnpj_teste)

# print(f"CNPJ: {cnpj_teste}")
# print(f" -> Arrecadação Direta? {'SIM' if res_arr else 'NÃO'}")
# print(f" -> Associado Sindicato? {'SIM' if res_soc else 'NÃO'}")