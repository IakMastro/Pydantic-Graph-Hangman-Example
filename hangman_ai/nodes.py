from dataclasses import dataclass, field
from typing import Annotated, List

from pydantic_ai import Agent, ModelMessage
from pydantic_graph import BaseNode, GraphRunContext, Edge, End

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
    :ivar ask_agent_messages: A list of messages exchanged with an external agent during the game.
    :type ask_agent_messages: List[ModelMessage]
    """
    tries: int = 5
    word: str | None = None
    letters_remaining: set[str] | None = None
    guesses: List[str] = field(default_factory=list)
    ask_agent_messages: List[ModelMessage] = field(default_factory=list)


@dataclass
class GenerateWord(BaseNode[HangmanState]):
    """
    Handles the generation of a word for a hangman game and updates the game state accordingly.

    This class is responsible for generating a word for the hangman game using an external
    word generation agent. The generated word is updated in the game state, and other
    attributes like remaining letters, guesses, and messages related to the agent are
    also initialized or updated. This class plays an integral role in setting up a new
    hangman game round with a context-aware approach.
    """

    async def run(
            self,
            ctx: GraphRunContext[HangmanState],
    ) -> Annotated[GuessLetter, Edge(label="Generate the word")]:
        result = await random_word_agent.run(
            """
            Act as the word generator for a hangman game.
            
            I want you to generate a simple word that is 5 characters long.
            This word is something that is used often in everyday speech. 
            """
        )
        ctx.state.word = result.output
        ctx.state.letters_remaining = set(result.output)
        ctx.state.guesses = []
        ctx.state.ask_agent_messages += result.all_messages()
        return GuessLetter()


@dataclass
class GuessLetter(BaseNode[HangmanState]):
    """
    Represents a step in the Hangman game where a player guesses a letter.

    This class inherits from BaseNode, parameterized with HangmanState, and is designed
    to prompt the user for a letter guess in the Hangman game. The primary purpose of this
    class is to handle the user's input, check if the guessed letter has already been
    provided, and update the game state accordingly. If the letter has already been guessed,
    it prompts the user again.
    """

    async def run(
            self,
            ctx: GraphRunContext[HangmanState],
    ) -> Annotated[EvaluateAnswer, Edge(label="Guess the letter")]:
        answer = input("Guess a letter: ")
        if answer in ctx.state.guesses:
            print("You already guessed that letter!")
            await self.run(ctx)
        ctx.state.guesses.append(answer)
        return EvaluateAnswer(answer)


@dataclass
class EvaluateAnswer(BaseNode[HangmanState]):
    """
    Represents a node in a graph that evaluates a player's guess in a Hangman game.

    Processes the player's guess, updates the game state accordingly, and determines
    the next step (e.g., continuing the game with another guess or ending the game).

    :ivar answer: The current guessed letter from the player.
    :type answer: str
    """
    answer: str

    async def run(
            self,
            ctx: GraphRunContext[HangmanState],
    ) -> Annotated[End, Edge(label="Evaluate the guess")] | Annotated[GuessLetter, Edge(label="Guess the next letter")]:
        if self.answer not in ctx.state.letters_remaining:
            print(f"You guessed {self.answer}, that's not in the word!")
            ctx.state.tries -= 1
            if ctx.state.tries == 0:
                return End(f"You lose! The word was {ctx.state.word}.")
        else:
            print(f"You guessed {self.answer}, that's in the word!")
            ctx.state.letters_remaining.remove(self.answer)
        print(f"You have {ctx.state.tries} tries left and {len(ctx.state.letters_remaining)} letters remaining")
        if len(ctx.state.letters_remaining) == 0:
            return End(f"You win! You found {ctx.state.word} in {len(ctx.state.guesses)} guesses! Congratulations!")
        return GuessLetter()
