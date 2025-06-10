
# Disponibilização de APIs Web com FastAPI

Este exemplo demonstra como disponibilizar Web APIs usando a biblioteca **fastAPI**.

O arquivo `server.py` recebe imagens no endereço `http://localhost:8000/predict` via POST e envia como resposta um JSON contendo as informações de resposta.

O arquivo `client.py` demonstra como trocar mensagens com o servidor. Ele le uma imagem do disco, envia para o servico e mostra o resultado (JSON) na tela.


## Setup

Instale as bibliotecas necessárias fazendo:

```bash
python -m pip intall -r requirements.txt
```

Além da biblioteca fastapi, a biblioteca uvicorn permite subir vários processos para tratar mútiplas requisições em paralelo.


## Execução

Para executar o server, faça:

```bash
python server.py
```

Para executar o cliente, faça:

```bash
python client.py
```


## Como executar com vários *workers*

Por padrão, o servidor vai atender uma requisição até o final antes de atender a próxima. Isto significa que enquanto ele estiver realizando uma operação custosa, ele será incapaz de receber outras requisições. Se o processamento de imagme for demorado, por exemplo, o sistema vai estar "indisponível" por períodos longos, o que não é desejável.

Temos algumas alternativas para lidar com este problema:
1. Realizar operações de I/O de assíncrona, isto é, o sistema pausa e vai atender outra requisição enquanto, por exemplo, a imagem está sendo lida.
1. Executar várias instâncias (*cópias do processo*) do servidor.
1. Realizar o processamento demorado em outra thread (com memória compartilhada) ou em outro processo (sem memória compartilhada) para deixar o server livre.

### Operações de I/O Assíncronas

O código do servidor já ilustra como realizar estas operações:

```python
image_bytes = await file.read()
```

A parte onde aguardamos `file.read()` não é bloqueante e permite que outras solicitações sejam manipuladas.

### Executar várias instâncias do servidor (*workers*)

Para executar várias cópias do servidor capazes de atender requisições em paralelo, basta modificar a chamada do aplicativo de:

```python
uvicorn.run(app, host="0.0.0.0", port=8000)
```

para:

```python
uvicorn.run("server:app", host="0.0.0.0", port=8000, workers=4)
```

Note que é necessário modificar o primeiro argumento da função para uma string contendo `<nome do arquivo.py>:app`. O parâmetro `workers=4` define que vamos executar 4 processos.

### Executar processamento demorado em outra thread/processo

O comando `run_in_executor` pode ser usado para processar a tarefa pesada em outra thread ou processo:

```python
import asyncio

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    image_bytes = await file.read()

    #######################################################
    # Executa o processamento em outra thread ou processo
    #######################################################
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, my_function, image_bytes)

    return JSONResponse(content=result)

def my_function(image_bytes):
    """Código pesado e síncrono como chamada de modelo
    ou algoritmo de processamento de imagens."""

```

O primeiro parâmetro de `run_in_executor` define se será criada uma nova thread ou um novo processo:
- Threads são criadas se você usar o executor padrão None ou um `ThreadPoolExecutor`.
- Processo são criados se você usar um `ProcessPoolExecutor` como argumento.

Threads compartilham a memória e informações do processo pai. Se for carregado um modelo de aprendizado de máquina, ele será compartilhado entre threads. Por outro lado, o interpretador python é incapaz de realizar operações em paralelo usando um processo apenas devido ao [GIL lock](https://realpython.com/python-gil/). Algumas bibliotecas como `pytorch` para redes neurais, liberam o `GIL` e permitem processamento de fato em paralelo.

Processos possuem cópias individuais de tudo que foi criado na memória, portanto eles usam mais recursos, mas possuem maior independência e sempre são capazes de realizar operações em paralelo.

