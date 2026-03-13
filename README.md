# Pydantic Graph Example - Hangman

This is a hangman game using Pydantic Graph.

## How to run

```bash
uv lock
uv run python -m hangman_ai.main --help
```

> Note: You need a valid OPENAI API key to run this.
>
> The environment variable `OPENAI_API_KEY` should be set.
>
> ex. `export OPENAI_API_KEY=<API_KEY>`

## Short Explanation

![Hangman Graph](img/hangman_graph.png)

The graph above shows the structure of the hangman game.

It is a simple graph with three nodes:

1. The first node is an agent that generates a random word that is used to play the game.
2. The second node is the player that tries to guess the word.
3. The third node is the game itself which validates the guess and updates the state of the game.

If the player guesses the word correctly, the game ends with a success message.
Otherwise, if the player runs out of guesses, the game ends with a failure message.

The graph is represented using Pydantic Graph. 1.0.0 is the version of Pydantic Graph used in this project.

The game is an cli implemented with typer. The three commands that it supports are:

1. `run` - Starts the game and plays the game synchronously.
2. `cli` - Starts the game and plays the game asynchronously. It stores the game state in a persistent file.
3. `save` - It exports the graph into an image file.

> Warning: The `cli` command is not recommended for production use, but only to test the game and how each
> step of the game works.
>
> Note: The beta Pydantic Graph does not support the `cli` command.
> Checkout the [beta branch](https://github.com/IakMastro/Pydantic-Graph-Hangman-Example/tree/beta) to see the game implemented with the beta version of Pydantic Graph.
