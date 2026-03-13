import asyncio
from pathlib import Path
from typing import Annotated

import typer
from pydantic_graph import Graph, End
from pydantic_graph.persistence.file import FileStatePersistence

from hangman_ai.nodes import GuessLetter, GenerateWord, EvaluateAnswer, HangmanState

hangman_graph = Graph(
    nodes=[GenerateWord, GuessLetter, EvaluateAnswer],
    state_type=HangmanState
)

app = typer.Typer()


@app.command(name="run")
def run_as_continuous():
    """
    Executes the Hangman game in continuous mode, initializing the necessary state and components
    to facilitate the gameplay. This function serves as the main entry point for running the
    game using asynchronous execution.

    :return: The final output of the Hangman gameplay after completion.
    :rtype: None
    """
    state = HangmanState()
    node = GenerateWord()
    end = asyncio.run(hangman_graph.run(node, state=state))
    print(f"END: {end.output}")


@app.command(name="cli")
def run_as_cli(
        letter: Annotated[str | None, typer.Argument()] = None,
        path: Annotated[str, typer.Argument()] = "state.json"
):
    """
    Execute the CLI command for playing the Hangman game.

    This function is responsible for running the Hangman game via the command line
    interface. It initializes game state, processes user input, and interacts with
    the Hangman game graph. Depending on whether a saved game state is available,
    it either resumes the previous game or starts a new one. The game continues
    until the user completes the game or exits.

    :param letter: Optional; A guessed letter provided by the user. If omitted and
                   a game is resumed, the system will prompt that the letter is
                   missing. Must not be a previously guessed letter for the
                   current game.
    :param path: The file path to the JSON file used for persisting and loading
                 game states. Defaults to "state.json".
    :return: None
    """
    async def _run():
        persistence = FileStatePersistence(Path(path))
        persistence.set_graph_types(hangman_graph)

        if snapshot := await persistence.load_next():
            print(f"Loaded snapshot: {snapshot}")
            state = snapshot.state
            if letter is None:
                print("Letter is missing")
                exit()
            if letter in state.guesses:
                raise ValueError(f"You already guessed {letter}")
            state.guesses.append(letter)
            node = EvaluateAnswer(answer=letter)
        else:
            print("No snapshot found, starting a new game.")
            state = HangmanState()
            node = GenerateWord()

        async with hangman_graph.iter(
                node,
                state=state,
                persistence=persistence,
        ) as run:
            while True:
                node = await run.next()
                if isinstance(node, End):
                    print(f"END: {node.data}")
                    history = await persistence.load_all()
                    print('history:', '\n'.join(str(e.node) for e in history), sep='\n')
                    print("Finished!")
                    break
                if isinstance(node, GuessLetter):
                    break

    asyncio.run(_run())


@app.command(name="save")
def save_graph(
        path: Annotated[str, typer.Argument()] = "../img/hangman_graph.png"
):
    """
    Saves the hangman graph as an image file.

    This function uses the `mermaid_save` method from the `hangman_graph`
    module to save the graph representation of the hangman game starting from
    the `GenerateWord` node. The output image is saved in the specified
    location and format.

    :param path: The file path where the image of the hangman graph
                 will be saved. Defaults to "../img/hangman_graph.png".
    :type path: str
    :return: None
    """
    hangman_graph.mermaid_save(path, start_node=GenerateWord, image_type="png")


if __name__ == "__main__":
    app()
