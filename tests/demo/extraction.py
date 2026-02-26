from src.core.config import Config
from src.core.files import FileData
from src.core.llm.factory import LLMFactory, LLMProvider


def main():
    config = Config.load("data/config.yaml")
    llm: LLMProvider = LLMFactory.build(config["llm"], config)

    img = FileData.from_path("data/docs-web/cnh/cnh_exemplo.jpg")

    result = llm.generate(
        "Extraia o nome, cpf e data de nascimento da pessoa em formato json.",
        imgs=[img],
    )

    print(result.text)


if __name__ == "__main__":
    main()
