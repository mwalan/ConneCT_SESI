import cv2
import numpy as np # Necessário para .var() implicitamente com Laplacian

def calcular_variancia_laplaciano(imagem_cv):
    # Calcula a variância do operador Laplaciano da imagem.
    # Quanto menor o valor, maior a probabilidade da imagem estar embaçada.
    # Converte a imagem para escala de cinza
    cinza = cv2.cvtColor(imagem_cv, cv2.COLOR_BGR2GRAY)
    # Calcula o Laplaciano da imagem e depois a variância
    # cv2.CV_64F é usado para evitar perda de informação com valores negativos
    # que podem ocorrer ao aplicar o Laplaciano.
    variancia_laplaciano = cv2.Laplacian(cinza, cv2.CV_64F).var()
    return variancia_laplaciano

def verificar_desfoque(caminho_imagem, limiar):
    """
    Verifica se uma imagem está embaçada e imprime o resultado no terminal.

    Args:
        caminho_imagem (str): O caminho para o arquivo de imagem.
        limiar (float): O valor do limiar. Abaixo disso, a imagem é considerada embaçada.
    """
    # Carrega a imagem
    imagem = cv2.imread(caminho_imagem)

    # Verifica se a imagem foi carregada corretamente
    if imagem is None:
        print(f"Erro: Não foi possível carregar a imagem em '{caminho_imagem}'.")
        print("Resultado: Imagem não processada (erro ao carregar).")
        return

    # Calcula a métrica de desfoque (variância do Laplaciano)
    variancia = calcular_variancia_laplaciano(imagem)

    # Imprime os resultados
    print(f"--- Análise de Desfoque para: {caminho_imagem} ---")
    print(f"Variância do Laplaciano: {variancia:.2f}")
    print(f"Limiar de desfoque definido: {limiar}")

    # Determina se a imagem está embaçada
    if variancia < limiar:
        print("Resultado: A imagem provavelmente está EMBAÇADA.")
    else:
        print("Resultado: A imagem provavelmente está NÍTIDA.")
    print("--------------------------------------------------")

if __name__ == "__main__":
    # --- CONFIGURAÇÃO ---
    # Coloque o caminho da sua imagem aqui
    # caminho_da_minha_imagem = "data/docs-web/cnh_tremida.jpg"  
    caminho_da_minha_imagem = "data/docs-web/cnh/cnh_tremida.jpg"
    # Defina o limiar de desfoque. Valores menores indicam mais desfoque.
    # Experimente com diferentes valores para suas imagens (50, 100, 150, etc.)
    meu_limiar_de_desfoque = 100.0 #AJUSTAR O VALOR E VERIFICAR SE UMA IMAGEM PNG POSSUI UM LIMIAR LAPLACIANO DIFERENTE DE UMA JPG
    # --- FIM DA CONFIGURAÇÃO ---
    img = cv2.imread(caminho_da_minha_imagem)

    if img is None:
        print(f"ERRO CRÍTICO: Imagem não encontrada em '{caminho_da_minha_imagem}'. Verifique o caminho.")
    else:
        print("Imagem original carregada. Aplicando verificacao...")
    # Chama a função para verificar o desfoque
        verificar_desfoque(caminho_da_minha_imagem, meu_limiar_de_desfoque)

    # Exemplo com outra imagem e outro limiar (opcional)
    # caminho_outra_imagem = "outra_foto_sua.png"
    # outro_limiar = 75.0
    # verificar_desfoque_no_terminal(caminho_outra_imagem, outro_limiar)