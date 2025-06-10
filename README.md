
# 🚀 ConneCT - SESI

O projeto tem como objetivos realizar a validação automática de um conjunto de documentos enviados como arquivos de imagem e  automatizar a lógica de atribuição de descontos.

## ⚙️ Setup

Instale as bibliotecas necessárias para executar o projeto com o comando abaixo:

```bash
python -m pip install -r requirements.txt
```

## ✅ Execução

### Sistema de Validação

Execute o comando abaixo a partir da raíz do projeto para subir o sistema de validação:

```bash
python src/app/server.py
```

O sistema estará disponível em `http://localhost:8000`.


### Usando o Sistema

Para entender como usar o sistema via requisições web, é provido um script de teste em `tests/demo/client.py`. Ele pode ser executado fazendo:

```bash
python tests/demo/client.py
```

## 💻 Informações para Desenvolvedores

### Arquitetura do Sistema

#### Servidor

O script `server.py` utiliza a biblioteca [fastapi](https://fastapi.tiangolo.com/) para disponibilizar os endpoints do sistema.

- Ao receber uma requisição em `validate/`, a requisição é adicionada em uma fila de trabalho para evitar que realizar tarefas com alto custo computacional no servidor web.

- Ao receber uma requisição em `result/`, buscamos o status do job na fila e o retornamos.

#### Fila

A fila gerencia validações de documentos a serem feitas por workers rodando em background. O plano é que a fila seja implementada usando, por exemplo, Redis, mas por enquanto ela é armazenada apenas em memória.

- Ao invocar o método `add`, o job é adicionado em uma lista.

- Ao invocar o método `get_result`, o job é removido da lista e enviado para o `Validator` para validação do documento. Ao resultado é adicionado um campos de status informando que a requisição foi concluída.

- ⚠️ Como a fila está em memória, **o server vai ficar indisponível enquanto o `Validator` estiver processando**. A única alternativa neste momento é executar o `server.py` com mais workers.

#### Validator

O `Validator` é uma abstração para tornar fácil trocar as funções de validação de documentos. As demais partes do sistema conversam com o `Validator` e este interage com as diferentes implementações das funções de validação. Só ele saberá se a validação está sendo feita com Gemini ou OpenCV, por exemplo.

### Roadmap

Veja a [lista de atividades](Atividades.txt).