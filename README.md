
# 🚀 ConneCT - SESI

O projeto tem como objetivos realizar a validação automática de um conjunto de documentos enviados como arquivos de imagem e  automatizar a lógica de atribuição de descontos.

## ⚙️ Setup

Instale o Redis usando os comandos abaixo no Ubuntu ou usando WSL no Windows:

```bash
curl -fsSL https://packages.redis.io/gpg | sudo gpg --dearmor -o /usr/share/keyrings/redis-archive-keyring.gpg

echo "deb [signed-by=/usr/share/keyrings/redis-archive-keyring.gpg] https://packages.redis.io/deb $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/redis.list

sudo apt update && sudo apt install redis redis-server -y
```

Instale as bibliotecas necessárias para executar o projeto com o comando abaixo:

```bash
python -m pip install -r requirements.txt
```

## ✅ Execução

### Redis

O Redis é um banco de dados em memória usado para manter a fila de execução de tarefas. Para executá-lo, use o comando abaixo (Ubuntu ou Windows/WSL rodando Ubuntu):

```bash
sudo service redis-server start
```

Você pode se conectar ao Redis para inspecionar o banco usando o comando abaixo:

```bash
redis-cli
```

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

### Como Funciona

O cliente envia o tipo de documento a ser analisado e a imagem que será utilizada para extrair os dados (até o momento o programa não funciona com documentos PDF).

Antes de validar um documento a partir dos dados extraídos, o programa verifica se as informações estão legíveis e, caso não estejam, retornam o resultado como `invalid` seguido por uma flag de `status` que informa que o motivo da invalidez é o documento estar ilegível.

Estando o documento legível, o processo segue para a validação dos dados. Até o momento, o programa recebe um tipo de documento e valida esse documento baseado em alguns campos, que estão definidos no código, que devem coincidir com as informações passadas no forms, sendo esses:
- Para uma CNH, devem coincidir Nome, CPF, RG e Data de Nascimento
- Para um RG, devem coincidir Nome, RG, e Data de Nascimento
- Para um cartão de CPF, devem coincidir Nome, CPF  e Data de Nascimento
- Para uma certidão de nascimento, devem coincidir Nome, Data de Nascimento, Número da Certidão e Data de Emissão
- Para um documento de identidade (versão nova), devem coincidir Nome, CPF e Data de Nascimento

No fim, o programa retorna um JSON `result` indicando se o documento é válido ou não e informações sobre a possível invalidez, bem como os dados extraídos do documento caso este seja legível.


### Roadmap

Veja a [lista de atividades](Atividades.txt).
