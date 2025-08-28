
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

### Workers

Para executar 4 workers para realizar a validação em background:

```bash
python ./src/app/huey_workers.py src.core.queue.huey_conn -w 4
```

### Sistema de Validação (API Server)

Execute o comando abaixo a partir da raíz do projeto para subir o sistema de validação:

```bash
python src/app/server.py
```

O sistema estará disponível em `http://localhost:8000`.


### Exeplo de Uso do Sistema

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

A fila gerencia validações de documentos a serem feitas por workers rodando em background. A fila foi implementada usando a biblioteca `huey` por ser compatível com ambientes windows e linux (diferente do Celery que é mais robusto, mas é executável no Windows). No arquivo `src\core\queue.py`, existem as funções:

- `huey_add_validation_task` que adiciona uma tarefa de executar uma validação em background e retorna o identificador da tarefa.
- `huey_get_result` que retorna o status de uma tarefa a partir de seu identificador.


#### Validator

O `Validator` é uma abstração para tornar fácil trocar as funções de validação de documentos. As demais partes do sistema conversam com o `Validator` e este interage com as diferentes implementações das funções de validação. Só ele saberá se a validação está sendo feita com Gemini ou OpenCV, por exemplo.

### Fluxo de Dados no Sistema

O cliente envia o tipo de documento a ser analisado e a imagem que será utilizada para extrair os dados (até o momento o programa não funciona com documentos PDF).

Antes de validar um documento a partir dos dados extraídos, o programa verifica se as informações estão legíveis e, caso não estejam, retornam o resultado como `invalid` seguido por uma flag de `status` que informa que o motivo da invalidez é o documento estar ilegível.

Estando o documento legível, o processo segue para a validação dos dados. Até o momento, o programa recebe um tipo de documento e valida esse documento baseado em alguns campos. No caso da validação de CPF e RG, o documento enviado pode ser de vários tipos (CNH, RG, Cartão de CPF, etc.) e portanto a extração e validação é feita de forma genérica, para que possa ser aplicada a qualquer documento possível. Os campos usados para validação estão definidos no código e devem coincidir com as informações passadas no forms, sendo esses:
- Para um documento que verifica o RG, devem coincidir Nome, RG, e Data de Nascimento
- Para um documento que verifica o CPF, devem coincidir Nome, CPF  e Data de Nascimento
- Para uma certidão de nascimento, devem coincidir Nome, Data de Nascimento e Número da Certidão
- Para uma carteira de trabalho (CTPS), devem coincidir Nome, Data de Nascimento e CPF;
- Para um comprovante de residência, devem coincidir Nome, Rua do endereço, Número do endereço e CEP do endereço;
- Para uma carteira de vacinação, devem coincidir Nome e Data de Nascimento;
- Para um contracheque, devem coincidir Nome e CPF;

No fim, o programa retorna um JSON `result` indicando se o documento é válido ou não e informações sobre a possível invalidez, bem como os dados extraídos do documento caso este seja legível.


### Roadmap

Veja a [lista de atividades](Atividades.txt).


### Known Issues

- Em caso de arquivo PDF, apenas a imagem da primeira página é extraída (ver queue.py:huey_add_validation_task)
