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

```mermaid
---
title: Hangman Game
---
stateDiagram-v2
    direction LR
    generate_word
    guess_letter
    state decision <<choice>>
    evaluate_answer
    state decision_2 <<choice>>
    end_game
    [*] --> generate_word
    generate_word --> guess_letter
    guess_letter --> decision
    decision --> guess_letter
    decision --> evaluate_answer
    evaluate_answer --> decision_2
    decision_2 --> guess_letter
    decision_2 --> end_game
    end_game --> [*]
```

The graph above shows the structure of the hangman game.

It is a simple graph with four nodes:

1. The first node is an agent that generates a random word that is used to play the game.
2. The second node is the player that tries to guess the word.
3. The third node is the game itself, which validates the guess and updates the state of the game.
4. The fourth node is the end of the game and prints to the player if they have won or lost.

If the player guesses the word correctly, the game ends with a success message.
Otherwise, if the player runs out of guesses, the game ends with a failure message.

The graph is represented using Pydantic Graph. 1.0.0 is the version of Pydantic Graph used in this project.

The game is implemented using the beta api that is currently in development.

If you want to see the game implemented with the original API, please refer to
the [Master Branch](https://github.com/IakMastro/Pydantic-Graph-Hangman-Example).
