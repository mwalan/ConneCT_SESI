from openai import OpenAI
import os

# Configure a chave da API
os.environ["OPENAI_API_KEY"] = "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"
client = OpenAI()

# Caminho do PDF
pdf_path = "data/docs-web/teste-pdf/2.pdf"

# Faz upload do PDF
with open(pdf_path, "rb") as f:
    uploaded_file = client.files.create(
        file=f,
        purpose="assistants"
    )

# Envia o arquivo e o prompt para o modelo ChatGPT
response = client.chat.completions.create(
    model="gpt-4.1",
    messages=[
        {"role": "system", "content": "Você é um assistente que analisa PDFs."},
        {"role": "user", "content": [
            {"type": "input_text", "text": "O que há no arquivo?"},
            {"type": "input_file", "file_id": uploaded_file.id}
        ]}
    ]
)

# Exibe o resultado
print(response.choices[0].message.content)
