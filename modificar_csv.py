import pandas as pd

# Defina o nome do seu arquivo de entrada e do novo arquivo de saída.
arquivo_entrada = '../dados_filtrados_100.csv'
arquivo_saida = '../dados_filtrados_100ok.csv'

try:
    # --- ALTERAÇÃO PRINCIPAL AQUI ---
    # Tente ler o CSV especificando o ponto e vírgula como separador.
    # Se o seu separador for outro (como tab, use '\t'), altere aqui.
    df = pd.read_csv(arquivo_entrada, sep=';')

    # Se o código acima falhar, pode ser um problema de "engine".
    # A engine 'python' é mais lenta, mas mais flexível. Descomente a linha abaixo para testar:
    # df = pd.read_csv(arquivo_entrada, sep=';', engine='python')

    # Verifica se a coluna 'path' existe no arquivo.
    if 'Path' in df.columns:
        # Garante que a coluna 'path' seja do tipo string para evitar erros.
        df['Path'] = df['Path'].astype(str)

        # 1. Remove o prefixo 'D:/MatriculaOnline/' (ignorando maiúsculas/minúsculas)
        #    e o substitui por '../'.
        # O parâmetro regex=False garante que os caracteres sejam tratados literalmente.
        df['Path'] = df['Path'].str.replace('D:/MatriculaOnline/', '../', case=False, regex=False)

        # 2. Troca todas as barras invertidas ('\') por barras normais ('/').
        df['Path'] = df['Path'].str.replace('\\', '/', regex=False)

        # Salva o DataFrame modificado em um novo arquivo CSV, usando o mesmo separador.
        df.to_csv(arquivo_saida, index=False, sep=';')

        print(f"O arquivo foi processado com sucesso! As alterações foram salvas em '{arquivo_saida}'.")

    else:
        print(f"Erro: A coluna 'path' não foi encontrada no arquivo '{arquivo_entrada}'. Verifique os nomes das colunas.")

except FileNotFoundError:
    print(f"Erro: O arquivo '{arquivo_entrada}' não foi encontrado. Verifique se ele está no mesmo diretório que o script.")
except Exception as e:
    print(f"Ocorreu um erro inesperado: {e}")
    print("\nDICA: Verifique se o separador (sep=';') está correto para o seu arquivo CSV.")