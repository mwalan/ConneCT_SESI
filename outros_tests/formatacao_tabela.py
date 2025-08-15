import csv

def filtrar_csv(arquivo_entrada, arquivo_saida):
    """
    Lê um arquivo CSV, filtra as linhas com base na coluna 'TipoArquivo'
    e salva o resultado em um novo arquivo CSV.

    As colunas esperadas no arquivo de entrada são:
    TipoArquivo;Path;NomeAluno;CPFAluno;NomeResponsavel;CPFResponsavel;Processo

    A função manterá apenas as linhas onde 'TipoArquivo' for 'CPF' ou 'RG'.

    Argumentos:
        arquivo_entrada (str): O caminho para o arquivo CSV de entrada.
        arquivo_saida (str): O caminho para o arquivo CSV de saída.
    """
    try:
        # Abre o arquivo de entrada para leitura e o de saída para escrita. [5]
        with open(arquivo_entrada, mode='r', newline='', encoding='latin-1', errors='replace') as f_entrada, \
        open(arquivo_saida, mode='w', newline='', encoding='latin-1') as f_saida:


            # Cria objetos de leitor e escritor de CSV, especificando o ponto e vírgula como delimitador. [1]
            leitor_csv = csv.reader(f_entrada, delimiter=';')
            escritor_csv = csv.writer(f_saida, delimiter=';')

            # Lê e escreve o cabeçalho no novo arquivo.
            cabecalho = next(leitor_csv)
            escritor_csv.writerow(cabecalho)

            # Itera sobre cada linha do arquivo de entrada.
            for linha in leitor_csv:
                # Verifica se o valor da primeira coluna ('TipoArquivo') é 'CPF' ou 'RG'. [6, 8]
                if (
                    linha and
                    linha[0].strip().upper() in ('CPF', 'RG', 'Certidao', 'CTPS - Dados') and
                    linha[1].strip().lower().endswith(('.jpg', '.jpeg', '.jfif', '.png'))
                ):
                    escritor_csv.writerow(linha)
        
        print(f"Arquivo '{arquivo_saida}' foi criado com sucesso contendo os dados filtrados.")

    except FileNotFoundError:
        print(f"Erro: O arquivo de entrada '{arquivo_entrada}' não foi encontrado.")
    except Exception as e:
        print(f"Ocorreu um erro inesperado: {e}")

# --- Exemplo de como usar a função ---

# 1. Crie um arquivo chamado 'dados_alunos.csv' com o seguinte conteúdo:
# TipoArquivo;Path;NomeAluno;CPFAluno;NomeResponsavel;CPFResponsavel;Processo
# CPF;C:\docs\joao.pdf;João da Silva;111.222.333-44;Maria da Silva;999.888.777-66;PROC001
# RG;C:\docs\ana.pdf;Ana Souza;1234567;Carlos Souza;87654321;PROC002
# Historico;C:\docs\pedro.pdf;Pedro Martins;222.333.444-55;Julia Martins;777.666.555-44;PROC003
# CPF;C:\docs\mariana.pdf;Mariana Lima;333.444.555-66;Roberto Lima;666.555.444-33;PROC004

# 2. Defina os nomes dos arquivos de entrada e saída.
arquivo_de_entrada = '../copia_dicionario.csv'
arquivo_de_saida = '../dados_filtrados.csv'

# 3. Chame a função para executar a filtragem.
filtrar_csv(arquivo_de_entrada, arquivo_de_saida)