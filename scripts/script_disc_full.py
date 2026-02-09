import pickle
import mimetypes
import time
from io import BytesIO
from google.api_core.exceptions import ResourceExhausted
from src.app.cnpj import VerificadorEmpresas
import src.app.cnpj2 as cnpj2
import src.app.cnae as cnae
import urllib3

# Silencia o aviso de conexão insegura (HTTPS)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

#from src.core.validators.gemini import extract_fields

def get_organization_info_with_gen_ai(path):
    # (Mantido igual ao anterior)
    img_bytes = None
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
    extraido = None
    max_retries = 10

    for attempt in range(max_retries):
        try:
            # extraido = extract_fields(...) 
            return extraido
        except ResourceExhausted:
            if attempt < max_retries - 1:
                time.sleep(1)
            else:
                return None
        except Exception as e:
            print(f"Erro genérico na extração de {path}: {e}")
            return None
    return None

def processar_txt_limpo(input_file):
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            conteudo = f.read()
    except FileNotFoundError:
        print(f"Erro: O arquivo '{input_file}' não foi encontrado.")
        return []

    blocos = conteudo.strip().split('\n\n')
    dados_estruturados = []

    for bloco in blocos:
        linhas = bloco.strip().split('\n')
        if len(linhas) >= 3:
            item = {
                'path': linhas[0].strip(),
                'razao_social': linhas[1].strip(),
                'cnpj': linhas[2].strip()
            }
            dados_estruturados.append(item)

    return dados_estruturados

def calcular_desconto_e_motivo(cnpj, nome, sistema):
    """
    Função auxiliar para determinar o desconto e o motivo.
    Versão Completa: Analisa CNAE Principal E Secundários (Corrigido).
    """
    data = cnae.consulta_cnpj(cnpj)
    
    desconto = '0%'
    motivo = 'Sem critérios atendidos'
    
    eh_associado = False
    
    if data:
        cnae_principal = data.get("cnae_principal")
        cnaes_secundarios = data.get("cnaes_secundarios", [])
        
        # --- CORREÇÃO 1: Desempacotar o Principal ---
        # Pega apenas o primeiro valor (True/False) e ignora a mensagem (_)
        is_cnae_industrial, _ = cnae.verificar_cnae_industrial(cnae_principal)
        
        # --- CORREÇÃO 2: Filtrar apenas o booleano nos Secundários ---
        # Acessamos [0] para pegar o True/False de cada tupla retornada
        is_cnae_industrial_secundarios = [cnae.verificar_cnae_industrial(c)[0] for c in cnaes_secundarios]
        
        # Lógica Principal (Prioridade)
        if is_cnae_industrial:
            eh_associado = sistema.verificar_associado_sindicato(cnpj)
            if eh_associado:
                desconto = '20%'
                motivo = 'Indústria (CNAE Principal) Associada'
            else:
                desconto = '10%'
                motivo = 'Indústria (CNAE Principal)'
        
        # Lógica Secundária (Só entra se o Principal não for indústria)
        elif any(is_cnae_industrial_secundarios):
            eh_associado = sistema.verificar_associado_sindicato(cnpj)
            if eh_associado:
                desconto = '20%'
                motivo = 'Indústria (CNAE Secundário) Associada'
            else:
                desconto = '10%'
                motivo = 'Indústria (CNAE Secundário)'
        
        else:
            motivo = 'CNAEs (Principal e Secundários) não Industriais'

    else:
        # Se falhar a API do CNAE, tenta verificar se é associado direto
        eh_associado = sistema.verificar_associado_sindicato(cnpj)
        if eh_associado:
            desconto = '10%'
            motivo = 'Associado (Dados CNAE indisponíveis)'
    
    # Lógica do CINDES (Acumulativa ou Substitutiva)
    if sistema.verificar_cindes(nome):
        desconto = '20%'
        if motivo != 'Sem critérios atendidos':
            motivo += ' + Parceiro CINDES'
        else:
            motivo = 'Parceiro CINDES'
            
    return desconto, motivo

def main():
    ARQUIVO_DESCONTOS = 'DESCONTOS_ASSOCIADOS_E_CONVENIADOS.xlsx' 
    ARQUIVO_CINDES = 'Empresas Cindes.csv'
    ARQUIVO_SAIDA = 'relatorio_descontos_completo.txt' # Nome atualizado
    
    print("Carregando bases de dados...")
    sistema = VerificadorEmpresas(ARQUIVO_DESCONTOS, ARQUIVO_CINDES)
    
    result = processar_txt_limpo('src/app/cnpj.txt')
    
    print(f"Processando {len(result)} empresas (Principal + Secundários). Salvando em: {ARQUIVO_SAIDA}...")

    with open(ARQUIVO_SAIDA, 'w', encoding='utf-8') as f_saida:
        
        # Cabeçalho do arquivo
        f_saida.write(f"{'RAZÃO SOCIAL':<40} | {'CNPJ':<18} | {'DESCONTO':<10} | {'MOTIVO'}\n")
        f_saida.write("-" * 120 + "\n")

        for i in result:
            if i is not None:
                cnpj = i['cnpj']
                nome = i['razao_social']
                
                # Calcula
                desconto, motivo = calcular_desconto_e_motivo(cnpj, nome, sistema)

                # Print no Console
                print(f"Empresa: {nome[:20]}... | Desconto: {desconto} | Motivo: {motivo}")

                # Escreve no Arquivo
                linha = f"{nome:<40} | {cnpj:<18} | {desconto:<10} | {motivo}\n"
                f_saida.write(linha)

    print("\nProcessamento concluído com sucesso!")

if __name__ == "__main__":
    main()