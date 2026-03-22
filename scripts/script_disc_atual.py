import time
from io import BytesIO
# A exceção padrão do Gemini/Google Cloud.
from google.api_core.exceptions import ResourceExhausted
from src.core.discounts.cnpj import VerificadorEmpresas
import src.core.discounts.cnpj2 as cnpj2
import src.core.discounts.cnae as cnae
import urllib3

# Silencia o aviso de conexão insegura (HTTPS)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def processar_txt_limpo(input_file):
    """
    Lê o arquivo de entrada contendo path, razão social e cnpj.
    """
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
    Implementa a lógica completa do discountsV2:
    1. Verifica CNAE Principal (Indústria).
    2. Se não for indústria, verifica se é Associado direto.
    3. Se não for associado, verifica Opção Simples + CNAE Secundário.
    4. Verifica CINDES (sobrepõe/complementa).
    """
    data = cnae.consulta_cnpj(cnpj)
    
    desconto = '0%'
    motivo = 'CNPJ Inválido'
    
    if data:
        cnae_principal = data.get("cnae_principal")
        
        # Correção do retorno de tupla (bool, msg)
        is_cnae_industrial, _ = cnae.verificar_cnae_industrial(cnae_principal)

        if is_cnae_industrial:
            # Caso 1: É Indústria no CNAE Principal
            eh_associado = sistema.verificar_associado_sindicato(cnpj)
            if eh_associado:
                desconto = '20%'
                motivo = 'Indústria (Principal) + Associado'
            else:
                desconto = '10%'
                motivo = 'Indústria (Principal)'
        else: 
            # Caso 2: Não é Indústria no Principal
            eh_associado = sistema.verificar_associado_sindicato(cnpj)
            
            if eh_associado:
                desconto = '10%'
                motivo = 'Associado (Não Industrial)'
            else:
                # Caso 3: Verifica Simples Nacional + CNAE Secundário
                simples_nacional = data.get("opcao_simples")
                if simples_nacional:
                    cnae_sec = data.get("cnaes_secundarios", [])
                    is_cnae_sec_industria = False
                    
                    # Itera sobre os secundários para achar alguma indústria
                    for c in cnae_sec:
                        verify, _ = cnae.verificar_cnae_industrial(c)
                        if verify:
                            is_cnae_sec_industria = True
                            break
                    
                    if is_cnae_sec_industria:
                        desconto = '10%'
                        motivo = 'Simples Nac. + Secundário Indústria'
                    else:
                        desconto = '0%'
                        motivo = 'Simples Nac., mas sem CNAE Secundário Indústria'
                else:
                    desconto = '0%'
                    motivo = 'Não tem CNAE primario Industria, Não Associado e Não Optante pelo Simples Nac.'

    # Lógica do CINDES (Verificada por último conforme discountsV2)
    # Se for CINDES, garante 20%.
    if sistema.verificar_cindes(nome):
        desconto = '20%'
        if motivo == 'CNPJ Inválido' or motivo == 'Não tem CNAE primario Industria, Não Associado e Não Optante pelo Simples Nac.':
            motivo = 'Parceiro CINDES'
        else:
            motivo += ' + CINDES'

    if sistema.obter_porcentagem_convenio(nome) > desconto:
        desconto = sistema.obter_porcentagem_convenio(nome)
        motivo = 'Convênio'
    
        
    return desconto, motivo

def main():
    # Arquivos de configuração e dados
    ARQUIVO_DESCONTOS = 'DESCONTOS_ASSOCIADOS_E_CONVENIADOS.xlsx' 
    ARQUIVO_CINDES = 'Empresas Cindes.csv'
    ARQUIVO_SINDIFER = 'empresas_sindifer.xlsx'
    # Arquivo de entrada (lista de CNPJs)
    ARQUIVO_ENTRADA = 'src/app/cnpj.txt'
    # Arquivo de saída (relatório)
    ARQUIVO_SAIDA = 'relatorio_descontos_completo_v3_convenios.txt' 
    
    print("Carregando bases de dados (Excel/CSV)...")
    try:
        sistema = VerificadorEmpresas(ARQUIVO_DESCONTOS, ARQUIVO_CINDES, ARQUIVO_SINDIFER )
    except Exception as e:
        print(f"Erro crítico ao carregar bases de dados: {e}")
        return
    
    print(f"Lendo lista de empresas em: {ARQUIVO_ENTRADA}")
    result = processar_txt_limpo(ARQUIVO_ENTRADA)
    
    print(f"Processando {len(result)} empresas com lógica completa (V2).")
    print(f"Salvando resultados em: {ARQUIVO_SAIDA}...\n")

    with open(ARQUIVO_SAIDA, 'w', encoding='utf-8') as f_saida:
        
        # Cabeçalho do arquivo formatado
        # Aumentei o espaço da coluna MOTIVO para caber as descrições mais longas da V2
        header = f"{'RAZÃO SOCIAL':<40} | {'CNPJ':<18} | {'DESC.':<6} | {'MOTIVO'}\n"
        f_saida.write(header)
        f_saida.write("-" * 120 + "\n")

        for i, item in enumerate(result):
            if item is not None:
                cnpj = item['cnpj']
                nome = item['razao_social']
                
                # Calcula usando a lógica V2
                desconto, motivo = calcular_desconto_e_motivo(cnpj, nome, sistema)

                # Feedback visual no console
                print(f"[{i+1}/{len(result)}] {nome[:25]:<25} -> {desconto} ({motivo})")

                # Escreve no Arquivo
                linha = f"{nome:<40} | {cnpj:<18} | {desconto:<6} | {motivo}\n"
                f_saida.write(linha)

    print(f"\nProcessamento concluído! Verifique o arquivo '{ARQUIVO_SAIDA}'.")

if __name__ == "__main__":
    main()