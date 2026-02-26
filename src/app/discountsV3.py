import mimetypes
import pickle
import time
from io import BytesIO

import cnae as cnae
import cnpj2 as cnpj2
import urllib3
from cnpj import VerificadorEmpresas
from google.api_core.exceptions import ResourceExhausted

# Import da validação
from src.core.config import Config
from src.core.image_data_extraction import image_data_extractor
from src.core.llm.factory import LLMFactory
from src.core.llm.types import LLMProvider

# Silencia o aviso de conexão insegura
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def get_organization_info_with_gen_ai(path):
    img_bytes = None

    # 1. Tenta ler o arquivo (unificado para evitar abrir duas vezes)
    try:

        with open(path, "rb") as f:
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

    config = Config.load("data/config.yaml")
    llm: LLMProvider = LLMFactory.build(config["llm"], config)

    for attempt in range(max_retries):
        try:
            # Tenta extrair
            extraido = image_data_extractor(
                llm,
                BytesIO(img_bytes),
                mime_type,
                [
                    "nome_pessoa",
                    "empresa para que trabalha",
                    "cpnj",
                    "nome fantasia",
                    "eh_dono(sim ou não)",
                ],
                [],
            )
            # Se der certo, sai do loop de retry imediatamente
            return extraido

        except ResourceExhausted:
            # Se for a última tentativa, não faz sleep, apenas deixa falhar/logar
            if attempt < max_retries - 1:
                print(
                    f"Quota excedida (429) em {path}. Tentativa {attempt + 1}/{max_retries}. Aguardando 1s..."
                )
                time.sleep(1)
            else:
                return None

        except Exception as e:
            # Captura outros erros genéricos da extração e para de tentar esse arquivo
            print(f"Erro genérico na extração de {path}: {e}")
            return None
    return None


def calcular_desconto_e_motivo(cnpj, nome, sistema):
    

    desconto = 0.0
    motivo = "Sem critérios atendidos"
    data = None

    # Só faz a requisição na API se existir um CNPJ e ele for diferente de "N/A"
    if cnpj and str(cnpj).upper() != "N/A" and str(cnpj).strip() != "":
        
        data = cnae.consulta_cnpj(cnpj)

    if data:
        cnae_principal = data.get("cnae_principal")
        is_cnae_industrial, _ = cnae.verificar_cnae_industrial(cnae_principal)

        if is_cnae_industrial:
            eh_associado = sistema.verificar_associado_sindicato(cnpj)
            if eh_associado:
                desconto = 0.20
                motivo = "Indústria (CNAE Principal) Associada"
            else:
                desconto = 0.10
                motivo = "Indústria (CNAE Principal)"
        else:
            eh_associado = sistema.verificar_associado_sindicato(cnpj)
            if eh_associado:
                desconto = 0.10
                motivo = "Associado (CNAE Principal) Associada"
            else:
                simples_nacional = data.get("opcao_simples")
                if simples_nacional:
                    cnae_sec = data.get("cnaes_secundarios", [])
                    is_cnae_sec_industria = False
                    for c in cnae_sec:
                        verify, _ = cnae.verificar_cnae_industrial(c)
                        if verify:
                            is_cnae_sec_industria = True
                            break

                    if is_cnae_sec_industria:
                        desconto = 0.10
                        motivo = "CNAE Secundario de industria"

    if sistema.verificar_cindes(nome):
        # Verifica se o desconto do CINDES (20%) é maior que o atual
        if 0.20 > desconto:
            desconto = 0.20
            motivo = "Parceiro CINDES"

    porcentagem_convenio = sistema.obter_porcentagem_convenio(nome)
    if porcentagem_convenio > desconto:
        desconto = porcentagem_convenio
        motivo = "Convênio"

    desconto_str = f"{int(desconto * 100)}%"

    return desconto_str, motivo


def main():
    # --- DEFINA O ARQUIVO ÚNICO AQUI ---
    ARQUIVO_ALVO = "adertes.jpeg"

    ARQUIVO_DESCONTOS = (
        "data/associados_conveniados/DESCONTOS_ASSOCIADOS_E_CONVENIADOS.xlsx"
    )
    ARQUIVO_CINDES = "data/cindes/Empresas Cindes.csv"
    ARQUIVO_SINDIFER = "data/sindifer/empresas_sindifer.xlsx"

    print(f"--- VERIFICADOR INDIVIDUAL (Apenas Primário) ---")
    print(f"Arquivo alvo: {ARQUIVO_ALVO}")

    print("Carregando bases de dados...")
    sistema = VerificadorEmpresas(ARQUIVO_DESCONTOS, ARQUIVO_CINDES, ARQUIVO_SINDIFER)

    print("Extraindo dados com IA...")
    dados = get_organization_info_with_gen_ai(ARQUIVO_ALVO)

    # dados = {
    #    'cpnj': '123',   # CNPJ da TOP SERVICE (exemplo do Sindifer)
    #    'razão social': 'Policia Militar - ES',
    #    'nome fantasia': 'Policia Militar - ES'
    # }

    if dados and dados.get("result") == "valid":
        
        # Acessa o dicionário interno que realmente contém os campos da IA
        info_extraida = dados.get("details", {}).get("dados", {})
        
        if info_extraida.get("empresa para que trabalha"):
            
            # Agora pegamos o cnpj e o nome do lugar certo
            cnpj = info_extraida.get("cpnj")
            nome = info_extraida.get("empresa para que trabalha", "Não identificado")

            print(f"\n[DADOS EXTRAÍDOS]")
            print(f"Razão Social: {nome}")
            print(f"CNPJ: {cnpj}")

            print("\n[ANÁLISE DE BENEFÍCIOS")
            desconto, motivo = calcular_desconto_e_motivo(cnpj, nome, sistema)

            print(f"DESCONTO APLICÁVEL: {desconto}")
            print(f"MOTIVO: {motivo}")
        else:
            print("\n[ERRO] O campo 'empresa para que trabalha' não foi encontrado no JSON retornado.")
            
    else:
        print("\n[ERRO] Não foi possível processar o arquivo. Verifique se o caminho está correto ou se a IA conseguiu extrair os dados.")


if __name__ == "__main__":
    main()
