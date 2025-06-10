import cv2
import requests
import matplotlib.pyplot as plt

def download_image(url, path):
    """Faz o download de uma imagem de uma URL e a salva localmente."""
    try:
        response = requests.get(url)
        # Verifica se a requisição foi bem-sucedida
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Falha ao baixar a imagem: {e}")
        return False
    
    # Escreve o conteúdo no arquivo
    with open(path, 'wb') as f:
        f.write(response.content)
    return True

url = "https://t3.ftcdn.net/jpg/11/62/92/42/360_F_1162924268_X9jGUvG7O4irouRjRXhJfkkjYyQDv6lF.jpg"
path = "chameleon.jpg"

# Invoca a função de download
if download_image(url, path):
    # Abre a imagem com opencv
    img_bgr = cv2.imread("chameleon.jpg")

    # VERIFICAÇÃO IMPORTANTE: Checa se o OpenCV conseguiu ler a imagem
    if img_bgr is None:
        print("Erro ao ler o arquivo de imagem com o OpenCV. O arquivo pode estar corrompido.")
    else:
        # Converte a imagem para RGB
        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)

        # Prepara a figura para exibição
        plt.figure(figsize=(10, 5)) # Opcional: ajusta o tamanho da figura

        # Mostra a imagem original (BGR)
        plt.subplot(1, 2, 1)
        plt.imshow(img_bgr)
        plt.title("Imagem BGR (Cores Invertidas)")
        plt.axis('off')

        # Mostra a imagem convertida (RGB)
        plt.subplot(1, 2, 2)
        plt.imshow(img_rgb)
        plt.title("Imagem RGB (Cores Corretas)")
        plt.axis('off')

        # COMANDO ESSENCIAL PARA EXIBIR A JANELA
        plt.show()