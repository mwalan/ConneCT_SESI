import os
import mimetypes
import time
from io import BytesIO
from google.api_core.exceptions import ResourceExhausted

# Importando seus módulos de verificação
from src.core.discounts.cnae import consulta_cnpj, verificar_cnae_industrial
from src.core.discounts.cnpj import VerificadorEmpresas
from src.core.image_data_extraction import image_data_extractor

def get_org_info(llm, file_bytes, mime_type):
    """Função auxiliar para chamar a extração de dados da IA"""
    prompt_fields = [
        "nome_pessoa",
        "empresa para que trabalha",
        "cpnj",
        "nome fantasia",
        "eh_dono(sim ou não)"
    ]
    
    for attempt in range(5):
        try:
            return image_data_extractor(llm, BytesIO(file_bytes), mime_type, prompt_fields, [])
        except ResourceExhausted:
            time.sleep(2)
        except Exception:
            return None
    return None

def calcular_beneficio(cnpj, nome_empresa):

    ARQUIVO_DESCONTOS = "data/associados_conveniados/DESCONTOS_ASSOCIADOS_E_CONVENIADOS.xlsx"
    ARQUIVO_CINDES = "data/cindes/Empresas Cindes.csv"
    ARQUIVO_SINDIFER = "data/sindifer/empresas_sindifer.xlsx"

    # Carrega o sistema de planilhas
    sistema = VerificadorEmpresas(ARQUIVO_DESCONTOS, ARQUIVO_CINDES, ARQUIVO_SINDIFER)
    
    desconto = 0.0
    motivo = "Sem critérios atendidos"
    data = None

    # Verifica se há CNPJ válido para consulta externa
    if cnpj and str(cnpj).upper() != "N/A" and str(cnpj).strip() != "":
        data = consulta_cnpj(cnpj)

    if data:
        cnae_principal = data.get("cnae_principal")
        is_cnae_industrial, _ = verificar_cnae_industrial(cnae_principal)

        if is_cnae_industrial:
            eh_associado = sistema.verificar_associado_sindicato(cnpj)
            if eh_associado:
                desconto = 0.20
                motivo = "Indústria (CNAE Principal) Associada"
            else:
                desconto = 0.10
                motivo = "Indústria (CNAE Principal)"
        else:
            # Caso não seja indústria principal, verifica se é associado
            eh_associado = sistema.verificar_associado_sindicato(cnpj)
            if eh_associado:
                desconto = 0.10
                motivo = "Associado (CNAE Principal) Associada"
            else:
                # Verifica Simples Nacional + CNAE Secundário de Indústria
                simples_nacional = data.get("opcao_simples")
                if simples_nacional:
                    cnae_sec = data.get("cnaes_secundarios", [])
                    is_cnae_sec_industria = False
                    for c in cnae_sec:
                        verify, _ = verificar_cnae_industrial(c)
                        if verify:
                            is_cnae_sec_industria = True
                            break

                    if is_cnae_sec_industria:
                        desconto = 0.10
                        motivo = "CNAE Secundario de industria"

    # Verificação CINDES (sobrescreve se for 20%)
    if sistema.verificar_cindes(nome_empresa):
        if 0.20 > desconto:
            desconto = 0.20
            motivo = "Parceiro CINDES"

    # Verificação de Convênios (sobrescreve se for maior)
    porcentagem_convenio = sistema.obter_porcentagem_convenio(nome_empresa)
    try:
        val_conv = float(porcentagem_convenio) if porcentagem_convenio else 0.0
        if val_conv > desconto:
            desconto = val_conv
            motivo = "Convênio"
    except (ValueError, TypeError):
        pass

    return f"{int(desconto * 100)}%", motivo