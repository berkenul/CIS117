# Vocabulary Quest

My final project for Fall 2026. It is a Python app that uses the Gemini API to teach
10 new words in any language, gives you a quiz on them, and saves your results in SQLite.
It has a Tkinter GUI.

## Demo video

[Watch the demo video](https://drive.google.com/file/d/1ySbnAZX4KqaQ_tWiscdcxphv0DctR2WA/view?usp=sharing)

## Files
git 
- `main.py` – the GUI (Tkinter), starts the app
- `gemini_helper.py` – asks Gemini for the words and the quiz, calculates the score
- `database.py` – SQLite functions (save session, save score, get history)

## How to run

1. Install the Gemini library:
   ```
   pip3 install -r requirements.txt
   ```
2. Make a `.env` file with your Gemini API key (I didn't upload mine):
   ```
   GEMINI_API_KEY=your key
   ```
3. Run the app:
   ```
   python3 main.py
   ```

## How to use

1. Type a language (like Spanish) and a topic (like food).
2. Click **LEARN WORDS** – you get 10 words with translations and example sentences.
3. Click **TAKE QUIZ** – answer the 5 questions and click **SUBMIT QUIZ**.
4. You see your score and the correct answers.
5. Click **MY HISTORY** to see your old words and quiz scores.
