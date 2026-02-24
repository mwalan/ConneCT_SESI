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
        
        # NOVO: Dicionário para armazenar dados da aba Convênios
        self.convenios_dict = {}             
        
        # Carrega a aba de Associados (existente)
        self._carregar_planilha_descontos(caminho_excel_descontos)
        
        # NOVO: Carrega especificamente a aba de Convênios
        self._carregar_aba_convenios_especifica(caminho_excel_descontos)
        
        self._carregar_planilha_cindes(caminho_csv_cindes)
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
        try:
        # Carrega o arquivo Excel original (.xlsx)
            wb = openpyxl.load_workbook(caminho, data_only=True)
            sheet = wb.active 
        
            count = 0
        
        # min_row=2 porque a linha 1 é o cabeçalho (empresa, cnpj)
            for row in sheet.iter_rows(min_row=2, values_only=True):
            # O CNPJ está na coluna B (índice 1 da tupla 'row')
                cnpj_raw = row[1]
            
                if cnpj_raw:
                # Converte para string por segurança antes de limpar
                    cnpj_limpo = self._limpar_cnpj(str(cnpj_raw))
                    if len(cnpj_limpo) >= 14:
                        self.associados_cnpjs.add(cnpj_limpo)
                        count += 1
                    
            print(f" -> Sucesso lendo SINDIFER (Excel). {count} CNPJs adicionados.")
        
        except FileNotFoundError:
            print(f"FALHA: Arquivo SINDIFER '{caminho}' não encontrado.")
        except Exception as e:
        # Agora qualquer erro será impresso de forma clara na tela
            print(f"FALHA ao ler o arquivo SINDIFER: {e}")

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
    

    def _carregar_aba_convenios_especifica(self, caminho):
        print(f"Carregando aba específica de CONVENIOS: {caminho}...")
        try:
            wb = openpyxl.load_workbook(caminho, data_only=True)
            
            sheet_convenios = None
            
            # Procura a aba pelo nome (flexível para acentos)
            for sheet in wb.worksheets:
                if "CONVENIO" in sheet.title.upper() or "CONVÊNIO" in sheet.title.upper():
                    sheet_convenios = sheet
                    break
            
            if not sheet_convenios:
                print("AVISO: Aba 'CONVENIOS' não encontrada no arquivo Excel.")
                return

            print(f" -> Aba encontrada: {sheet_convenios.title}")

            # Itera sobre as linhas (ajuste min_row conforme necessário, mantive 7 do original)
            for row in sheet_convenios.iter_rows(min_row=7, values_only=True):
                # Verificação de segurança: a linha precisa ter pelo menos 4 colunas
                if not row or len(row) < 4:
                    continue

                # Coluna 1 é o índice 0
                chave = row[0] 
                # Coluna 4 é o índice 3
                valor = row[3] 

                if chave:
                    # Limpeza básica (opcional, remove espaços extras)
                    chave_limpa = str(chave).strip()
                    
                    # Armazena no novo dicionário
                    self.convenios_dict[chave_limpa] = valor

            print(f" -> {len(self.convenios_dict)} registros carregados em 'convenios_dict'.")

        except Exception as e:
            print(f"ERRO ao ler aba Convenios: {e}")

    def obter_porcentagem_convenio(self, nome_busca):
        """
        Busca uma empresa na lista de convênios pelo nome e retorna o desconto/benefício.
        Faz uma busca flexível (parte do nome).
        """
        if not nome_busca:
            return "Nome inválido."

        # Normaliza o que o usuário digitou (Tira acento, põe maiúsculo)
        termo_buscado = self._normalizar_nome(nome_busca)
        
        # Percorre o dicionário de convênios
        for nome_empresa_original, info_desconto in self.convenios_dict.items():
            
            # Normaliza o nome que está no dicionário para comparar
            nome_empresa_norm = self._normalizar_nome(nome_empresa_original)
            
            # Verifica se o termo buscado está contido no nome da empresa (ou vice-versa)
            # Ex: Buscou "Outback" e achou "OUTBACK STEAKHOUSE" -> Verdadeiro
            if termo_buscado in nome_empresa_norm or nome_empresa_norm in termo_buscado:
                return info_desconto

        return "Empresa não encontrada nos convênios."

# ==========================================
# EXECUÇÃO
# ==========================================

ARQUIVO_DESCONTOS = 'DESCONTOS_ASSOCIADOS_E_CONVENIADOS.xlsx' 
ARQUIVO_CINDES = 'Empresas Cindes.csv'
ARQUIVO_SINDIFER = 'empresas_sindifer.xlsx'

# Instancia passando os 3 arquivos
sistema = VerificadorEmpresas(ARQUIVO_DESCONTOS, ARQUIVO_CINDES, ARQUIVO_SINDIFER)

# Teste visual
print("\n--- Teste de Busca de Convênio ---")
nome_para_testar = "AJUDES"  # Tente um nome que você sabe que existe
resultado = sistema.obter_porcentagem_convenio(nome_para_testar)

print(f"Busca: {nome_para_testar}")
print(f"Resultado: {resultado}")