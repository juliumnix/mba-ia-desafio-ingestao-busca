from search import search_prompt

EXIT_COMMANDS = {"", "sair", "exit", "quit"}


def main():
    print("Faça sua pergunta:")

    while True:
        try:
            question = input("\nPERGUNTA: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if question.lower() in EXIT_COMMANDS:
            break

        try:
            answer = search_prompt(question)
        except Exception as exc:
            answer = f"Erro ao consultar o PDF: {exc}"

        print(f"RESPOSTA: {answer}")


if __name__ == "__main__":
    main()
