import cv2
import numpy as np
from skimage.restoration import richardson_lucy
from skimage.util import img_as_float, img_as_ubyte
import matplotlib.pyplot as plt

def create_motion_blur_kernel(size, angle):
    """
    Cria um kernel (PSF) para simular um desfoque de movimento.
    
    Args:
        size (int): O comprimento do desfoque em pixels.
        angle (float): O ângulo do desfoque em graus. 0 grau é horizontal.
        
    Returns:
        numpy.ndarray: O kernel de desfoque normalizado.
    """
    kernel = np.zeros((size, size))
    
    # Converte o ângulo para radianos e calcula o ponto final da linha
    angle_rad = np.deg2rad(angle)
    center = size // 2
    dx = np.cos(angle_rad)
    dy = -np.sin(angle_rad) # Negativo pois o eixo y da imagem cresce para baixo
    
    # Desenha a linha no kernel
    # cv2.line aceita apenas coordenadas inteiras, então usamos uma aproximação
    x1 = int(round(center - (size - 1) / 2 * dx))
    y1 = int(round(center - (size - 1) / 2 * dy))
    x2 = int(round(center + (size - 1) / 2 * dx))
    y2 = int(round(center + (size - 1) / 2 * dy))

    cv2.line(kernel, (x1, y1), (x2, y2), 1.0)
    
    # Normaliza o kernel para que a soma de seus elementos seja 1
    kernel /= kernel.sum()
    
    return kernel

# --- INÍCIO DO SCRIPT PRINCIPAL ---

# 1. PARÂMETROS DE AJUSTE (A PARTE MAIS IMPORTANTE!)
# -------------------------------------------------------------------------
# >>> VOCÊ PRECISA AJUSTAR ESSES VALORES PARA COMBINAR COM O DESFOQUE DA SUA IMAGEM <<<

# Caminho para a sua imagem naturalmente borrada
IMAGE_PATH = "../../data/docs-web/rg/rg_embacado.jpg" 

# Tamanho do desfoque (comprimento do "arrasto" em pixels)
# Tente valores entre 10 e 100
KERNEL_SIZE = 35

# Ângulo do desfoque em graus (0 = horizontal, 90 = vertical)
# Olhe para sua imagem e tente adivinhar a direção do "arrasto"
KERNEL_ANGLE = 45

# Número de iterações do algoritmo. Mais iterações podem dar resultados mais nítidos,
# mas também podem amplificar o ruído. Comece com 20-30.
NUM_ITERATIONS = 25
# -------------------------------------------------------------------------


# 2. CARREGAMENTO E PREPARAÇÃO
print(f"Carregando imagem de: {IMAGE_PATH}")
# Usamos imread com -1 para carregar a imagem como está, incluindo canal alfa se houver
image_bgr = cv2.imread(IMAGE_PATH)

if image_bgr is None:
    print(f"ERRO CRÍTICO: Imagem não encontrada em '{IMAGE_PATH}'. Verifique o caminho.")
    exit()

# Converte de BGR (OpenCV) para RGB (scikit-image, matplotlib)
image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)

# Converte a imagem para float no intervalo [0, 1], que é o formato esperado pelo skimage
image_float = img_as_float(image_rgb)

# 3. CRIAÇÃO DO KERNEL E DECONVOLUÇÃO
print("Criando o kernel de desfoque de movimento...")
print(f"Parâmetros: Tamanho={KERNEL_SIZE}, Ângulo={KERNEL_ANGLE}°")
psf_kernel = create_motion_blur_kernel(KERNEL_SIZE, KERNEL_ANGLE)

print("Aplicando deconvolução Richardson-Lucy... Isso pode levar alguns segundos.")

# --- INÍCIO DA ALTERAÇÃO ---
# Como a sua versão do skimage não suporta 'channel_axis',
# vamos processar cada canal de cor separadamente.

deblurred_channels = []
# Itera sobre os canais da imagem (eixo 2: R, G, B)
for i in range(image_float.shape[2]):
    # Pega um canal de cor por vez
    channel = image_float[:, :, i]
    
    print(f"Processando canal {i+1}/3...")
    
    # Aplica a deconvolução no canal único (2D), sem 'channel_axis'
    deblurred_channel = richardson_lucy(
        channel, psf_kernel, num_iter=NUM_ITERATIONS, clip=True
    )
    deblurred_channels.append(deblurred_channel)

# Empilha os canais processados de volta em uma imagem colorida
deblurred_image = np.stack(deblurred_channels, axis=-1)
# --- FIM DA ALTERAÇÃO ---

# 4. CONVERSÃO E SALVAMENTO
# Converte a imagem de volta para 8-bit (0-255) para salvar e exibir
deblurred_image_ubyte = img_as_ubyte(deblurred_image)

# Converte de RGB para BGR para salvar com o OpenCV
deblurred_image_bgr = cv2.cvtColor(deblurred_image_ubyte, cv2.COLOR_RGB2BGR)

output_filename = "rg_desembacado_final.png"
cv2.imwrite(output_filename, deblurred_image_bgr)
print(f"\nSUCESSO! Imagem processada salva como '{output_filename}'")


# 5. EXIBIÇÃO DOS RESULTADOS
# Usamos Matplotlib para exibir as imagens lado a lado para fácil comparação
fig, axes = plt.subplots(1, 3, figsize=(18, 6))
ax = axes.ravel()

ax[0].imshow(image_rgb)
ax[0].set_title("Imagem Original Borrada")
ax[0].axis('off')

# Mostra o kernel que foi usado para a correção
ax[1].imshow(psf_kernel, cmap='gray')
ax[1].set_title(f"Kernel (Tamanho: {KERNEL_SIZE}, Ângulo: {KERNEL_ANGLE}°)")
ax[1].axis('off')

ax[2].imshow(deblurred_image)
ax[2].set_title(f"Imagem Desembaçada ({NUM_ITERATIONS} iterações)")
ax[2].axis('off')

plt.tight_layout()
plt.show()

print("\nScript finalizado.")