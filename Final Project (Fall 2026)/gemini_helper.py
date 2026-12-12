# gemini_helper.py
# Author: Berk Enul
# Course: CIS 117 - Fall 2026
# Assignment: Final Project - Vocabulary Quest
#
# Gemini functions - gets the words and the quiz

import os
import json
from google import genai

MODEL = "gemini-3.5-flash-lite"


def load_env_file():
    """loads the api key from the .env file"""
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                if "=" in line:
                    name, value = line.strip().split("=", 1)
                    os.environ[name] = value.strip().strip('"')


def get_client():
    """makes the gemini client"""
    load_env_file()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise Exception("No API key found")
    return genai.Client(api_key=api_key)


def clean_json(text):
    """removes the ```json part and converts the text to a list"""
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")          # take out the ```
        if text.startswith("json"):
            text = text[4:]             # take out json
    return json.loads(text)


def ask_gemini(prompt):
    """sends the prompt to gemini and returns a list"""
    client = get_client()
    response = client.models.generate_content(model=MODEL, contents=prompt)
    return clean_json(response.text)


def get_vocabulary(language, topic):
    """gets 10 words for the language and topic"""
    prompt = f"""Give me 10 {language} vocabulary words about the topic "{topic}"
for a beginner. Answer ONLY with a JSON list, no other text.
Each item must look like this:
{{"word": "word in {language}",
  "translation": "English translation",
  "sentence": "a short sentence in {language} using the word",
  "sentence_translation": "the English translation of the sentence"}}"""

    words = ask_gemini(prompt)
    return words[:10]   # only keep 10


def get_quiz(language, words):
    """gets a 5 question quiz using the words"""
    # put the words in a string for the prompt
    word_list = ""
    for w in words:
        word_list += w["word"] + " = " + w["translation"] + "\n"

    prompt = f"""Make a quiz with 5 multiple choice questions for someone
learning {language}. Use ONLY these words:
{word_list}
Mix these types of questions:
- pick the correct English translation of a word
- pick the word that completes a {language} sentence
- match a word with its meaning
Answer ONLY with a JSON list, no other text. Each item must look like this:
{{"question": "the question",
  "choices": ["choice 1", "choice 2", "choice 3", "choice 4"],
  "answer": "the correct choice (exactly the same text as in choices)"}}"""

    quiz = ask_gemini(prompt)

    # make sure the answer is one of the choices, if not skip that question
    good_questions = []
    for q in quiz:
        if q["answer"] in q["choices"]:
            good_questions.append(q)
    return good_questions[:5]


def calculate_score(quiz, user_answers):
    """counts how many answers are right"""
    score = 0
    for i in range(len(quiz)):
        if user_answers[i] == quiz[i]["answer"]:
            score += 1
    return score
