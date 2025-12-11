import pickle
import mimetypes
import time
from io import BytesIO
from google.api_core.exceptions import ResourceExhausted
from cnpj import VerificadorEmpresas
import cnpj2 as cnpj2
import cnae as cnae
import urllib3

# Import da validação
from src.core.validators.gemini import extract_fields

# Silencia o aviso de conexão insegura
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def get_organization_info_with_gen_ai(path):
    img_bytes = None

    # 1. Tenta ler o arquivo (unificado para evitar abrir duas vezes)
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

    # 2. Lógica de Retry para o erro 429 (ResourceExhausted)
    extraido = None
    max_retries = 10

    for attempt in range(max_retries):
        try:
            # Tenta extrair
            extraido = extract_fields(
                BytesIO(img_bytes),
                mime_type,
                ["nome_pessoa", "razão social", 'cpnj', 'nome fantasia', 'eh_dono(sim ou não)'],
                []
            )
            # Se der certo, sai do loop de retry imediatamente
            return extraido

        except ResourceExhausted:
            # Se for a última tentativa, não faz sleep, apenas deixa falhar/logar
            if attempt < max_retries - 1:
                print(f"Quota excedida (429) em {path}. Tentativa {attempt + 1}/{max_retries}. Aguardando 1s...")
                time.sleep(1)
            else:
                return None

        except Exception as e:
            # Captura outros erros genéricos da extração e para de tentar esse arquivo
            print(f"Erro genérico na extração de {path}: {e}")
            return None
    return None

def calcular_desconto_e_motivo(cnpj, nome, sistema):
    data = cnae.consulta_cnpj(cnpj)
    desconto = '0%'
    motivo = 'Sem critérios atendidos'
    
    if data:
        cnae_principal = data.get("cnae_principal")
        cnaes_secundarios = data.get("cnaes_secundarios", [])
        
        # Correção do Bug da Tupla
        is_cnae_industrial, _ = cnae.verificar_cnae_industrial(cnae_principal)
        is_cnae_industrial_secundarios = [cnae.verificar_cnae_industrial(c)[0] for c in cnaes_secundarios]
        
        # 1. Verifica CNAE Principal
        if is_cnae_industrial:
            if sistema.verificar_associado_sindicato(cnpj):
                desconto, motivo = '20%', 'Indústria (Principal) Associada'
            else:
                desconto, motivo = '10%', 'Indústria (Principal)'
        
        # 2. Verifica CNAE Secundário
        elif any(is_cnae_industrial_secundarios):
            if sistema.verificar_associado_sindicato(cnpj):
                desconto, motivo = '20%', 'Indústria (Secundário) Associada'
            else:
                desconto, motivo = '10%', 'Indústria (Secundário)'
        else:
            motivo = 'Nenhum CNAE é Industrial'
    else:
        if sistema.verificar_associado_sindicato(cnpj):
            desconto, motivo = '10%', 'Associado (Dados CNAE indisponíveis)'
    
    if sistema.verificar_cindes(nome):
        desconto = '20%'
        motivo = motivo + ' + Parceiro CINDES' if motivo != 'Sem critérios atendidos' else 'Parceiro CINDES'
            
    return desconto, motivo

def main():
    # --- DEFINA O ARQUIVO ÚNICO AQUI ---
    ARQUIVO_ALVO = 'teste.jpg'
    
    ARQUIVO_DESCONTOS = 'DESCONTOS_ASSOCIADOS_E_CONVENIADOS.xlsx' 
    ARQUIVO_CINDES = 'Empresas Cindes.csv'

    print(f"--- VERIFICADOR INDIVIDUAL ---")
    print(f"Arquivo alvo: {ARQUIVO_ALVO}")
    
    print("Carregando bases de dados...")
    sistema = VerificadorEmpresas(ARQUIVO_DESCONTOS, ARQUIVO_CINDES)
    
    print("Extraindo dados com IA...")
    dados = get_organization_info_with_gen_ai(ARQUIVO_ALVO)
    
    if dados and dados.get('cpnj'):
        cnpj = dados.get('cpnj')
        nome = dados.get('razão social', 'Não identificado')
        
        print(f"\n[DADOS EXTRAÍDOS]")
        print(f"Razão Social: {nome}")
        print(f"CNPJ: {cnpj}")
        
        print("\n[ANÁLISE DE BENEFÍCIOS]")
        desconto, motivo = calcular_desconto_e_motivo(cnpj, nome, sistema)
        
        print(f"DESCONTO APLICÁVEL: {desconto}")
        print(f"MOTIVO: {motivo}")
    else:
        print("\n[ERRO] Não foi possível processar o arquivo. Verifique se o caminho está correto ou se a IA conseguiu ler o CNPJ.")

if __name__ == "__main__":
    main()