from doctr.io import DocumentFile
from doctr.models import ocr_predictor
from typing import Dict, List
import itertools

def print_lines(result):
    """Imprime todas as linhas extraídas pelo OCR, página por página"""
    for page_idx, page in enumerate(result.pages):
        print(f"\n📄 Página {page_idx + 1}")
        for block_idx, block in enumerate(page.blocks):
            for line_idx, line in enumerate(block.lines):
                line_text = ' '.join(word.value for word in line.words)
                print(f"[{page_idx}.{block_idx}.{line_idx}] {line_text}")


def create_search_map(search_list: List[str]) -> Dict[str, bool]:
    """Cria um mapa de busca com todas as entradas como False"""
    return {item: False for item in search_list}

def search_by_word(result, search_map: Dict[str, bool]) -> Dict[str, bool]:
    """Busca exata por palavras individuais"""
    for page in result.pages:
        for block in page.blocks:
            for line in block.lines:
                for word in line.words:
                    word_text = word.value
                    for key in search_map:
                        if not search_map[key] and key.lower() == word_text.lower():
                            search_map[key] = True
    return search_map

def search_by_line_partial_combinations(result, search_map: Dict[str, bool]) -> Dict[str, bool]:
    """Busca por combinações ordenadas de 2 até n-1 palavras da linha, ignorando palavras intermediárias"""
    for page in result.pages:
        for block in page.blocks:
            for line in block.lines:
                line_words = [word.value for word in line.words]
                n = len(line_words)
                if n < 2:
                    continue  # nada a fazer se a linha tem 1 ou 0 palavras
                for r in range(2, n):  # de 2 até n-1
                    for indices in itertools.combinations(range(n), r):
                        phrase = ' '.join(line_words[i] for i in indices)
                        for key in search_map:
                            if not search_map[key] and phrase.lower() == key.lower():
                                search_map[key] = True
    return search_map

def search_by_line(result, search_map: Dict[str, bool]) -> Dict[str, bool]:
    """Busca por linha completa (concatena todas as palavras da linha com espaço)"""
    for page in result.pages:
        for block in page.blocks:
            for line in block.lines:
                line_text = ' '.join(word.value for word in line.words)
                for key in search_map:
                    if not search_map[key] and key.lower() in line_text.lower():
                        search_map[key] = True
    return search_map

def search_by_two_lines_partial_combinations_no_space(result, search_map: Dict[str, bool]) -> Dict[str, bool]:
    """Busca por combinações ordenadas de 2 até n-1 palavras em duas linhas consecutivas, 
    fundindo a última palavra da 1ª linha com a primeira da 2ª linha"""
    for page in result.pages:
        for block in page.blocks:
            lines = block.lines
            for i in range(len(lines) - 1):
                words1 = [word.value for word in lines[i].words]
                words2 = [word.value for word in lines[i+1].words]
                if not words1 or not words2:
                    continue
                # Junta a última palavra da primeira linha com a primeira da segunda
                merged_word = words1[-1] + words2[0]
                all_words = words1[:-1] + [merged_word] + words2[1:]
                n = len(all_words)
                if n < 2:
                    continue
                for r in range(2, n):  # até n-1
                    for indices in itertools.combinations(range(n), r):
                        combined_text = ' '.join(all_words[j] for j in indices)
                        for key in search_map:
                            if not search_map[key] and combined_text.lower() == key.lower():
                                search_map[key] = True
    return search_map

def search_by_two_lines_no_space(result, search_map: Dict[str, bool]) -> Dict[str, bool]:
    """Busca concatenando duas linhas consecutivas sem espaço"""
    for page in result.pages:
        for block in page.blocks:
            lines = block.lines
            for i in range(len(lines) - 1):
                combined_text = ''.join(word.value for word in lines[i].words) + \
                               ''.join(word.value for word in lines[i+1].words)
                for key in search_map:
                    if not search_map[key] and key.lower() in combined_text.lower():
                        search_map[key] = True
    return search_map

def search_by_two_lines_partial_combinations_with_space(result, search_map: Dict[str, bool]) -> Dict[str, bool]:
    """Busca por combinações ordenadas de 2 até n palavras em duas linhas consecutivas, com espaço entre as palavras"""
    for page in result.pages:
        for block in page.blocks:
            lines = block.lines
            for i in range(len(lines) - 1):
                words1 = [word.value for word in lines[i].words]
                words2 = [word.value for word in lines[i+1].words]
                all_words = words1 + words2
                n = len(all_words)
                if n < 2:
                    continue
                for r in range(2, n + 1):
                    for indices in itertools.combinations(range(n), r):
                        combined_text = ' '.join(all_words[j] for j in indices)
                        for key in search_map:
                            if not search_map[key] and combined_text.lower() == key.lower():
                                search_map[key] = True
    return search_map


def search_by_two_lines_with_space(result, search_map: Dict[str, bool]) -> Dict[str, bool]:
    """Busca concatenando duas linhas consecutivas com espaço"""
    for page in result.pages:
        for block in page.blocks:
            lines = block.lines
            for i in range(len(lines) - 1):
                combined_text = ' '.join(word.value for word in lines[i].words) + \
                               ' ' + ' '.join(word.value for word in lines[i+1].words)
                for key in search_map:
                    if not search_map[key] and key.lower() in combined_text.lower():
                        search_map[key] = True
    return search_map

def main():
    # Carrega o modelo com suporte a caracteres latinos (português)
    model = ocr_predictor(
        det_arch='db_resnet50',
        reco_arch='sar_resnet31',
        pretrained=True
    )

    # Carrega a imagem
    doc = DocumentFile.from_images("cnh1.jpg")

    # Executa o OCR
    result = model(doc)

    result.show()
    # print_lines(result)

    # lista_busca = ["MAX WOLF FILHO", "29/07/1911", "MAX FILHO", "ETELVINA PACHECO WOLF", "JOAO PACHECO DOS SANTOS LIMA", "FRANCISCA DE SOUZA", "JOAO WOLF", "ANNA WOLF"]
    lista_busca = ["MIQUEIAS JONATAS DE LIRA SILVA", "27/09/1993", "JOEL VICENTE DA SILVA", "ELIZAMA RODRIGUES DE LIRA SILVA", "098.352.184-04", "8679570", "PE", "SDS"]
    # lista_busca = ["ANA PAULA DE MATOS MOTA", "13/09/1977", "VALDECI ALVES DE MATOS", "FRANCISCA ALVES DE MATOS", "877.319.831-53", "360823750", "SP", "SSP"]
    # lista_busca = ["JOAO VITOR DE SIQUEIRA", "21/05/1993", "JOAO AMERICO DE SIQUEIRA", "MARIA APARECIDA DE SIQUEIRA", "202.529.858-77", "29532065", "SP", "SSP"]
    # lista_busca = ["CREMILSON MARTINS DA SILVA", "02/07/1981", "048.409.556-03"]
    # lista_busca = ["FULANO DE TAL E SOBRENOME", "08/10/1900", "000.000.000-11"]
    # lista_busca = ["JOSÉ LUIZ BOGADO GONZALEZ", "23/04/1983", "2598376", "VICENTE BOGADO", "MADALENA QUEVEDO BOGADO"]
    # lista_busca = ["EDIOMAR FERRARI", "13/10/1988", "0581059920167", "PAULO CAETANO FERRARI", "VALDELIRIA PORFIRO FERRARI", "07420669910"]
    # lista_busca = ["FRANCISCO LAZARO ARAUJO DE MEDEIROS", "13/12/1944", "97002117900", "RAIMUNDO HONRIO DE MEDEIROS", "ANGEDIVA ARAUJO DE MEDEIROS", "03127834349"]
    # lista_busca = ["RICARDO DE CASTRO SANTOS", "07/11/964", "0259624268", "JOSE ALBERTO SANTOS LIMA", "ANA SANTA DE CASTRO LIMA", "328132105"]
    
    # Cria o mapa de busca
    search_map = create_search_map(lista_busca)

    # Executa as 7 estratégias de busca sequencialmente
    search_map = search_by_word(result, search_map)
    search_map = search_by_line_partial_combinations(result, search_map)
    search_map = search_by_line(result, search_map)
    search_map = search_by_two_lines_partial_combinations_no_space(result, search_map)
    search_map = search_by_two_lines_no_space(result, search_map)
    search_map = search_by_two_lines_partial_combinations_with_space(result, search_map)
    search_map = search_by_two_lines_with_space(result, search_map)

    # Exibe os resultados
    print("Resultados da busca:")
    for item, encontrado in search_map.items():
        status = "ENCONTRADO" if encontrado else "NÃO ENCONTRADO"
        print(f"{item}: {status}")

if __name__ == "__main__":
    main()