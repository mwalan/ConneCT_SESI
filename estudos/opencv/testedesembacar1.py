import cv2
import numpy as np

def unsharp_mask(image, kernel_size=(5, 5), sigma=1.0, amount=1.0, threshold=0):
    """
    Aplica a máscara de nitidez a uma imagem para realçar as bordas e desembaçar.
    """
    if image is None:
        return None
    try:
        blurred = cv2.GaussianBlur(image, kernel_size, sigma)
        image_float = image.astype(np.float32)
        blurred_float = blurred.astype(np.float32)
        sharpened_float = (amount + 1) * image_float - amount * blurred_float
        sharpened_float = np.clip(sharpened_float, 0, 255)
        sharpened_uint8 = sharpened_float.round().astype(np.uint8)

        if threshold > 0:
            diff = image.astype(np.int16) - blurred.astype(np.int16)
            low_contrast_mask = np.absolute(diff) < threshold
            np.copyto(sharpened_uint8, image, where=low_contrast_mask)
        return sharpened_uint8
    except Exception as e:
        print(f"Erro durante a execução de unsharp_mask: {e}")
        return None

# --- Início do Script Principal ---

# 1. PARÂMETROS DE AJUSTE
# Modifique estes valores para ajustar o resultado do desembaçamento
amount_param = 5.0   # Intensidade da nitidez (sugestão: 2.0 a 5.0)
sigma_param = 1.7    # Raio/tamanho do detalhe a ser aguçado (sugestão: 1.0 a 2.5)
threshold_param = 5  # Limiar para controle de ruído (sugestão: 0 a 10)

# 2. CAMINHOS E NOMES DE ARQUIVO
img_path = "../../data/docs-web/cnh_tremida.jpg"
output_filename = "cnh_desembacada_salva.png"

# 3. PROCESSAMENTO
print(f"Carregando imagem de: {img_path}")
img = cv2.imread(img_path)

if img is None:
    print(f"ERRO CRÍTICO: Imagem não encontrada em '{img_path}'. Verifique o caminho.")
else:
    print("Imagem original carregada. Aplicando o desembaçamento...")
    print(f"Parâmetros: amount={amount_param}, sigma={sigma_param}, threshold={threshold_param}")

    img_desembacada = unsharp_mask(img,
                                   kernel_size=(5, 5),
                                   amount=amount_param,
                                   sigma=sigma_param,
                                   threshold=threshold_param)

    if img_desembacada is not None:
        # 4. SALVAR O RESULTADO
        try:
            cv2.imwrite(output_filename, img_desembacada)
            print(f"\nSUCESSO! Imagem processada salva como '{output_filename}'")
        except Exception as e:
            print(f"ERRO ao salvar a imagem: {e}")
    else:
        print("ERRO: A função de desembaçamento não retornou uma imagem.")

print("\nScript finalizado.")