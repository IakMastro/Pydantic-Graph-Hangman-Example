import asyncio

from hangman_ai.graph import hangman_graph, HangmanState


async def run():
    """
    Executes the asynchronous game logic for the Hangman simulation.

    This function initializes the state of the Hangman game and triggers the
    main event loop to manage the game logic. The execution uses the HangmanState
    as the initial game state and coordinates with the hangman_graph for handling
    state transitions. The purpose is to facilitate the smooth execution of the
    Hangman simulation.

    :return: None
    """
    await hangman_graph.run(state=HangmanState())


if __name__ == "__main__":
    asyncio.run(run())
