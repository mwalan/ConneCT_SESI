import openpyxl
import csv
import re
import unicodedata

class VerificadorEmpresas:
    # 1. Alterado: Adicionado parâmetro caminho_csv_sindifer
    def __init__(self, caminho_excel_descontos, caminho_csv_cindes, caminho_csv_sindifer):
        self.arrecadacao_direta_roots = set() 
        self.associados_cnpjs = set()         
        self.cindes_nomes = set()             
        
        self._carregar_planilha_descontos(caminho_excel_descontos)
        self._carregar_planilha_cindes(caminho_csv_cindes)
        # 2. Chamada para carregar a nova tabela
        self._carregar_planilha_sindifer(caminho_csv_sindifer)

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
        
        encodings = ['utf-8-sig', 'latin-1', 'cp1252']
        sucesso = False

        for encoding in encodings:
            try:
                with open(caminho, mode='r', encoding=encoding) as f:
                    reader = csv.DictReader(f, delimiter=';')
                    
                    rows = list(reader) 
                    
                    if not rows:
                        print(f"Aviso: Arquivo CINDES vazio ou ilegível com {encoding}.")
                        continue

                    for row in rows:
                        nome = row.get('EMPRESA - RAZÃO SOCIAL') or row.get('Empresa') or row.get('Nome')
                        
                        if nome:
                            self.cindes_nomes.add(self._normalizar_nome(nome))
                    
                    print(f" -> Sucesso lendo CINDES com codificação: {encoding}")
                    sucesso = True
                    break 
            
            except UnicodeDecodeError:
                continue 
            except FileNotFoundError:
                print(f"ERRO CRÍTICO: Arquivo '{caminho}' não encontrado.")
                return
            except Exception as e:
                print(f"Erro genérico tentando ler Cindes: {e}")
                continue

        if not sucesso:
            print("FALHA: Não foi possível ler o arquivo CINDES com nenhum formato conhecido.")

    # 3. Novo método para carregar SINDIFER
    def _carregar_planilha_sindifer(self, caminho):
        print(f"Carregando planilha SINDIFER: {caminho}...")
        
        encodings = ['utf-8-sig', 'latin-1', 'cp1252']
        sucesso = False

        for encoding in encodings:
            try:
                with open(caminho, mode='r', encoding=encoding) as f:
                    # O arquivo sindifer usa vírgula como separador, baseado no cabeçalho 'empresa,cnpj'
                    reader = csv.DictReader(f, delimiter=',')
                    
                    rows = list(reader)
                    
                    if not rows:
                        continue

                    count = 0
                    for row in rows:
                        # Busca a coluna 'cnpj' (minúsculo conforme seu snippet)
                        cnpj_raw = row.get('cnpj') or row.get('CNPJ')
                        
                        if cnpj_raw:
                            cnpj_limpo = self._limpar_cnpj(cnpj_raw)
                            if len(cnpj_limpo) >= 14:
                                # Adiciona ao MESMO conjunto dos associados
                                self.associados_cnpjs.add(cnpj_limpo)
                                count += 1
                    
                    print(f" -> Sucesso lendo SINDIFER com {encoding}. {count} CNPJs adicionados.")
                    sucesso = True
                    break 
            
            except Exception:
                continue

        if not sucesso:
            print("FALHA: Não foi possível ler o arquivo SINDIFER.")

    def verificar_arrecadacao_direta(self, cnpj):
        cnpj_limpo = self._limpar_cnpj(cnpj)
        raiz_cnpj = cnpj_limpo[:8]
        return raiz_cnpj in self.arrecadacao_direta_roots

    def verificar_associado_sindicato(self, cnpj):
        # Como adicionamos os CNPJs do Sindifer no self.associados_cnpjs,
        # esta verificação agora contempla as duas tabelas automaticamente.
        cnpj_limpo = self._limpar_cnpj(cnpj)
        return cnpj_limpo in self.associados_cnpjs

    def verificar_cindes(self, nome_empresa):
        if not nome_empresa: return False
        
        nome_buscado = self._normalizar_nome(nome_empresa)
        
        if nome_buscado in self.cindes_nomes:
            return True
            
        for nome_cindes in self.cindes_nomes:
            if nome_buscado in nome_cindes: 
                return True
                
        return False

# ==========================================
# EXECUÇÃO
# ==========================================

ARQUIVO_DESCONTOS = 'DESCONTOS_ASSOCIADOS_E_CONVENIADOS.xlsx' 
ARQUIVO_CINDES = 'Empresas Cindes.csv'
ARQUIVO_SINDIFER = 'empresas_sindifer.xlsx - Sheet1.csv' # Nome do novo arquivo

# Instancia passando os 3 arquivos
sistema = VerificadorEmpresas(ARQUIVO_DESCONTOS, ARQUIVO_CINDES, ARQUIVO_SINDIFER)

# --- TESTES ---

# Teste Sindifer (Exemplo do snippet: TOP SERVICE - 00.973.749/0001-15)
cnpj_teste_sindifer = "00.973.749/0001-15"
res_sindifer = sistema.verificar_associado_sindicato(cnpj_teste_sindifer)

print(f"CNPJ Sindifer: {cnpj_teste_sindifer}")
print(f" -> Associado Sindicato (Inclui Sindifer)? {'SIM' if res_sindifer else 'NÃO'}")