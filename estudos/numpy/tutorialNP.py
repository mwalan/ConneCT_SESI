import numpy as np

def main():
 vetor1 = np.array([0, 1, 2, 3, 4])
 vetor2 = np.zeros(5)
 vetor3 = np.ones(5)
 aleatorio = np.random.default_rng()
 vetor4 = aleatorio.integers(6, size=(5))
 print(vetor1)
 print(vetor2)
 print(vetor3)
 print(vetor4)
 print()

 dimensoes = vetor1.ndim
 numElementos = vetor1.size
 formato = vetor1.shape
 print(f"A matriz tem {dimensoes} dimensoes e {numElementos} elementos, seguindo o formato {formato}.")
 print()

 vetor1[0] = 8
 vetor1[2] = 10
 vetor1[4] = 7
 print(vetor1)
 print()

 vetor1[0:3] = [0, 1, 2]
 vetor1[3:] = [3, 4]
 print(vetor1)
 print()

 matriz1 = vetor1.reshape(1, 5)
 print(matriz1)
 print()
 achatado1 = matriz1.reshape(-1)
 print(achatado1)
 print()

 matrizA = np.array([[1, 2, 3], [4, 5, 6]])
 matrizB = np.array([[1, 1, 1], [1, 1, 1]])
 matrizC = matrizA + matrizB
 matrizD = matrizA - matrizB
 matrizE = matrizA * matrizB
 matrizF = matrizA * 2
 transposta = matrizA.transpose()
 matrizG = matrizA @ transposta
 pseudoInv = np.linalg.pinv(matrizA)
 print(matrizC)
 print()
 print(matrizD)
 print()
 print(matrizE)
 print()
 print(matrizF)
 print()
 print(matrizG)
 print()
 print(transposta)
 print()
 print(pseudoInv)
 print()

 max = np.min(matrizA)
 min = np.max(matrizA)
 soma = np.sum(matrizA)
 media = np.mean(matrizA)
 print(max)
 print()
 print(min)
 print()
 print(soma)
 print()
 print(media)
 print()

 unicos, quantidades = np.unique(matrizA, return_counts=True)
 print(unicos)
 print()
 print(quantidades)
 print()



if __name__ == "__main__":
 main()