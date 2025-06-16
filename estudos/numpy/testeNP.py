import numpy as np

def main():
 bloco = np.array([[[0, 1, 2], [3, 4, 5]], [[6, 7, 8], [9, 10, 11]], [[12, 13, 14], [15, 16, 17]], [[18, 19, 20], [21, 22, 23]]])
 dimensoes = bloco.ndim
 numElementos = bloco.size
 formato = bloco.shape
 print(f"A matriz tem {dimensoes} dimensoes e {numElementos} elementos, seguindo o formato {formato}, de profundidade, linhas e colunas.")
 print(bloco)
 print()

 nova = bloco.reshape(3, 2, 4)
 dimensoes = nova.ndim
 numElementos = nova.size
 formato = nova.shape
 print(f"A matriz tem {dimensoes} dimensoes e {numElementos} elementos, seguindo o formato {formato}, de profundidade, linhas e colunas.")
 print(nova)
 print()

 matriz = np.array([[2, 3, 4, 2, 4], [1, 5, 5, 7, 2], [9, 9, 0, 1, 11]])
 print(matriz)
 print(matriz[1, 2])
 print(matriz[0:1])
 print()

 transposta = matriz.transpose()
 print(transposta)
 print(transposta[2, 1])
 print(transposta[0:1])

if __name__ == "__main__":
 main()