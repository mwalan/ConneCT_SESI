import pathlib
import google.generativeai as genai
import os

# Substitua "YOUR_API_KEY" pela sua chave de API real
genai.configure(api_key="AIzaSyCRq2QYDKGTPrby7yZDjWxCN0TRiGD7bSg")

# Faz o upload do arquivo
pdf_file = genai.upload_file(path=r"../../data/docs-web/cpf/cartao_azul_cpf.png", display_name="cartao_azul_cpf.png")

# Cria o modelo generativo
model = genai.GenerativeModel(model_name="gemini-2.0-flash-lite")

# Gera o conteúdo a partir do prompt com o arquivo
response = model.generate_content([pdf_file, "O que há no arquivo? Extraia os campos presentes no documento e as informações correspondetes. Exemplo: Nome: José da Silva Santos"])

# Imprime a resposta
print(response.text)
