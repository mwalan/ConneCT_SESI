import os
from PIL import Image

def deslizaImagem(imagem: Image.Image, delta: int) -> Image.Image:
  largura, altura = imagem.size
  delta = delta % largura
  if delta == 0:
      return imagem
  parte1 = imagem.crop((0, 0, delta, altura))
  parte2 = imagem.crop((delta, 0, largura, altura))
  imagem.paste(parte1, (largura - delta, 0, largura, altura))
  imagem.paste(parte2, (0, 0, largura - delta, altura))
  return imagem

def mesclaImagem(imagem1: Image.Image, imagem2: Image.Image) -> Image.Image:
    largura = imagem1.size[0] + imagem2.size[0]
    altura = max(imagem1.size[1], imagem2.size[1])
    imagem = Image.new("RGBA", (largura, altura))

    imagem.paste(imagem1)
    imagem.paste(imagem2, (imagem1.size[0], 0))

    return imagem

def redimensionarImagem(imagem: Image.Image, tamanho: tuple[int, int]) -> Image.Image:
  return imagem.resize(tamanho)

def rotacionarImagem(imagem: Image.Image, angulo: float) -> Image.Image:
  return imagem.rotate(angulo)

def main():
 entrada1 = "trashBin.jpg"
 tamanho1 = (128, 128)
 quadro1 = (0, 0, 64, 64)
 nome1, tipo1 = os.path.splitext(entrada1)
 thumb = nome1 + ".thumbnail"
 if(entrada1 != thumb):
     try:
         with Image.open(entrada1) as imagem1:
             imagem1.show()
             print(imagem1.format, imagem1.size, imagem1.mode)
             recorte = imagem1.crop(quadro1)
             recorte.show()
             print(recorte.format, recorte.size, recorte.mode)
             recorte = recorte.transpose(Image.Transpose.ROTATE_180)
             imagem1.paste(recorte, quadro1)
             imagem1.show()
             print(imagem1.format, imagem1.size, imagem1.mode)
             imagem1.thumbnail(tamanho1)
             imagem1.save(thumb, "JPEG")
             imagem1.show()
             print(imagem1.format, imagem1.size, imagem1.mode)
     except OSError:
         print("Erro ao converter", entrada1)
 
 
 entrada2 = "connect.png"
 nome2, tipo2 = os.path.splitext(entrada2)
 convertido = nome2 + ".jpg"
 if(entrada2 != convertido):
     try:
         with Image.open(entrada2) as imagem2:
             imagem2 = imagem2.convert("RGB")
             imagem2.save(convertido)
             deslizada = deslizaImagem(imagem2, 500)
             deslizada.show()
             mesclada = mesclaImagem(imagem2, imagem2)
             mesclada.show()
             mesclada = mesclada.convert("RGB")
             r, g, b = mesclada.split()
             invertida = Image.merge("RGB", (b, g, r))
             invertida.show()
     except OSError:
         print("Erro ao converter", entrada2)

         

 
if __name__ == "__main__":
 main()