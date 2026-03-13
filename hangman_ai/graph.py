from dataclasses import dataclass, field
from typing import List

from pydantic_ai import Agent
from pydantic_graph.beta import GraphBuilder, StepContext, TypeExpression

random_word_agent = Agent(
    "openai:gpt-5-mini",
    output_type=str
)


@dataclass
class HangmanState:
    """
    Represents the state of a Hangman game.

    This class encapsulates the essential information required to manage the
    state of a Hangman game, including tracking remaining attempts, the target
    word, the letters yet to be guessed, and the history of guesses made. It is
    designed to be used in conjunction with other game logic components.

    :ivar tries: The number of attempts remaining for the player to guess the
        word.
    :type tries: int
    :ivar word: The word to be guessed in the game. None if the word is not set.
    :type word: str | None
    :ivar letters_remaining: A set of letters in the word that have not been guessed
        yet. None if the word is not set.
    :type letters_remaining: set[str] | None
    :ivar guesses: A list of letters guessed by the player in the game.
    :type guesses: List[str]
    """
    tries: int = 5
    word: str | None = None
    letters_remaining: set[str] | None = None
    guesses: List[str] = field(default_factory=list)


g = GraphBuilder(
    state_type=HangmanState,
    output_type=bool
)


@g.step
async def generate_word(ctx: StepContext[HangmanState, None, None]) -> None:
    """
    Generate a 5-character word used in everyday speech for a hangman game.

    This function interacts with a random word agent to produce a suitable word
    that adheres to the game's criteria. It then updates the game state with
    the generated word and its associated remaining letters.

    :param ctx: The step context of type StepContext[HangmanState, None, None],
        representing the current state of the hangman game and facilitating
        data sharing between game steps.
    :return: None
    """
    result = await random_word_agent.run(
        """
        Act as the word generator for a hangman game.

        I want you to generate a simple word that is 5 characters long.
        This word is something that is used often in everyday speech. 
        """
    )
    ctx.state.word = result.output
    ctx.state.letters_remaining = set(result.output)
    return None


@g.step
async def guess_letter(ctx: StepContext[HangmanState, None, None]) -> str | None:
    """
    This function prompts the user to guess a letter for a hangman game.
    If the letter has already been guessed, the function notifies the user and does not add the duplicate guess.
    Otherwise, it adds the guessed letter to the list of previous guesses and returns it.

    :param ctx: The current step context contains the game's state. The state includes
        a list of previously guessed letters (`guesses`).
    :return: The guessed letter if it is new, or None if the guessed letter is a duplicate.
    :rtype: str | None
    """
    answer = input("Guess a letter: ")
    if answer in ctx.state.guesses:
        print("You already guessed that letter.")
        return None
    ctx.state.guesses.append(answer)
    return answer


@g.step
async def evaluate_answer(ctx: StepContext[HangmanState, None, str]) -> bool | None:
    """
    Evaluates the player's guessed letter during the game.

    Determines whether the guessed letter is present in the remaining letters of
    the target word. If the guessed letter is present, it is removed from the
    remaining letters. If the guessed letter is not present, the number of tries
    remaining is decremented. The function also checks if the game is won or lost
    based on the remaining letters and tries.

    :param ctx: Context of the current step in the game. Contains the player's
        input guess, the current game state, and related data.
    :type ctx: StepContext[HangmanState, None, str]

    :return: Returns `True` if the game is successfully won, `False` if all tries
        are used and the game is lost, and `None` if the game is still ongoing.
    :rtype: bool | None
    """
    if ctx.inputs not in ctx.state.letters_remaining:
        print(f"You guessed {ctx.inputs}, it's not in the word.")
        ctx.state.tries -= 1
        if ctx.state.tries == 0:
            return False
    else:
        print(f"You guessed {ctx.inputs}, it's in the word!")
        ctx.state.letters_remaining.remove(ctx.inputs)
    if len(ctx.state.letters_remaining) == 0:
        return True
    print(f"You have {ctx.state.tries} tries remaining and {len(ctx.state.letters_remaining)} letters remaining.")
    return None


@g.step
async def end_game(ctx: StepContext[HangmanState, None, bool]) -> None:
    """
    Ends the game by determining whether the player has won or lost, then providing a
    corresponding message. If the player successfully guessed the word, the function
    outputs a congratulatory message indicating the number of guesses it took. If the
    player failed to guess the word, a message revealing the correct word is displayed.

    :param ctx: The StepContext containing the game state, inputs, and result. It includes
                the current state of the game, including the word to guess, the guesses
                made so far, and whether the player successfully completed the game.
    :return: None
    """
    if ctx.inputs:
        print(f"You win! You found {ctx.state.word} in {len(ctx.state.guesses)} guesses! Congratulations!")
        return
    print(f"You lost! The word was: {ctx.state.word}.")


# Create and build the graph
g.add(
    g.edge_from(g.start_node).to(generate_word),
    g.edge_from(generate_word).to(guess_letter),
    g.edge_from(guess_letter).to(
        g.decision()
        .branch(g.match(str).to(evaluate_answer))
        .branch(g.match(object).to(guess_letter))
    ),
    g.edge_from(evaluate_answer).to(
        g.decision()
        .branch(g.match(bool).to(end_game))
        .branch(g.match(object).to(guess_letter))
    ),
    g.edge_from(end_game).to(g.end_node)
)
hangman_graph = g.build()

"""
The graph is:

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
"""
