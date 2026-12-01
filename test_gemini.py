
from config.llm import get_llm


def main():
    llm = get_llm()

    response = llm.invoke(
        "You are the AI assistant of TripMate. "
        "Introduce yourself in two sentences."
    )

    print("\n--- GEMINI RESPONSE ---\n")
    print(response.content)


if __name__ == "__main__":
    main()
