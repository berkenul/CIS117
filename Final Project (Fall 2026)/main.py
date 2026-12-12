# main.py
# Author: Berk Enul
# Course: CIS 117 - Fall 2026
# Assignment: Final Project - Vocabulary Quest
#
# Main file - the GUI (used the starter code from week 14)

from tkinter import *
from tkinter import messagebox
import gemini_helper
import database


class Window():

    def __init__(self):
        """sets up the window"""
        self.window = Tk()
        self.window.title("Vocabulary Quest")
        self.window.config(padx=15, pady=15)

        # current words and quiz
        self.language = ""
        self.words = []
        self.quiz = []
        self.session_id = None

        Label(self.window, text="Vocabulary Quest", font=("Arial", 18, "bold")).grid(row=0, column=0, columnspan=2, sticky=W)

        # language
        Label(self.window, text="Enter language (Spanish, French...): ").grid(row=1, column=0, sticky=W)
        self.language_entry = Entry(self.window, width=20, font=("Arial", 14), bg="white", fg="black", insertbackground="black", highlightthickness=1, highlightbackground="gray")
        self.language_entry.grid(row=2, column=0, sticky=W)

        # topic
        Label(self.window, text="Enter topic (food, travel, school...): ").grid(row=3, column=0, sticky=W)
        self.topic_entry = Entry(self.window, width=20, font=("Arial", 14), bg="white", fg="black", insertbackground="black", highlightthickness=1, highlightbackground="gray")
        self.topic_entry.grid(row=4, column=0, sticky=W)

        # buttons
        button_frame = Frame(self.window)
        button_frame.grid(row=5, column=0, columnspan=2, sticky=W, pady=5)
        Button(button_frame, text="LEARN WORDS", width=12, command=self.handle_learn).pack(side=LEFT)
        Button(button_frame, text="TAKE QUIZ", width=12, command=self.handle_quiz).pack(side=LEFT)
        Button(button_frame, text="MY HISTORY", width=12, command=self.handle_history).pack(side=LEFT)

        # output box
        self.output = Text(self.window, width=75, height=25, wrap=WORD, font=("Arial", 14), padx=8, pady=8,
                           bg="white", fg="black", insertbackground="black", highlightthickness=1, highlightbackground="gray")
        self.output.grid(row=6, column=0, columnspan=2, sticky=W, pady=(5, 0))

        database.create_tables()
        self.window.mainloop()

    def show(self, text):
        """clears the output and shows the text"""
        self.output.delete("1.0", END)
        self.output.insert(END, text)

    def handle_learn(self):
        """learn words button (part 1)"""
        language = self.language_entry.get().strip()
        topic = self.topic_entry.get().strip()

        if language == "" or topic == "":
            messagebox.showwarning("Missing info", "Please enter a language and a topic.")
            return

        self.show("Asking Gemini for words... please wait")
        self.window.update()   # update so the wait message shows

        try:
            self.words = gemini_helper.get_vocabulary(language, topic)
        except Exception as e:
            self.show("Something went wrong: " + str(e))
            return

        # save to database
        self.language = language
        self.session_id = database.save_session(language, topic, self.words)
        self.quiz = []

        # show the words
        text = f"10 {language} words about {topic}:\n\n"
        number = 1
        for w in self.words:
            text += f"{number}. {w['word']} = {w['translation']}\n"
            text += f"   {w['sentence']}\n"
            text += f"   ({w['sentence_translation']})\n\n"
            number += 1
        text += "When you are ready, click TAKE QUIZ!"
        self.show(text)

    def handle_quiz(self):
        """take quiz button (part 2)"""
        if len(self.words) == 0:
            messagebox.showwarning("No words", "Learn some words first!")
            return

        self.show("Asking Gemini for a quiz... please wait")
        self.window.update()

        try:
            self.quiz = gemini_helper.get_quiz(self.language, self.words)
        except Exception as e:
            self.show("Something went wrong: " + str(e))
            return

        self.show("Quiz is open in the other window. Good luck!")
        self.open_quiz_window()

    def open_quiz_window(self):
        """opens the quiz window"""
        self.quiz_window = Toplevel(self.window)
        self.quiz_window.title("Quiz")

        self.answer_vars = []   # answers
        row = 0
        for i in range(len(self.quiz)):
            q = self.quiz[i]
            Label(self.quiz_window, text=f"{i + 1}. {q['question']}",
                  font=("Arial", 12, "bold"), wraplength=500, justify=LEFT).grid(row=row, column=0, sticky=W, pady=(8, 0))
            row += 1

            var = StringVar(value="")
            self.answer_vars.append(var)
            for choice in q["choices"]:
                Radiobutton(self.quiz_window, text=choice, variable=var, value=choice).grid(row=row, column=0, sticky=W, padx=20)
                row += 1

        Button(self.quiz_window, text="SUBMIT QUIZ", command=self.submit_quiz).grid(row=row, column=0, pady=10)

    def submit_quiz(self):
        """checks answers and saves the score"""
        user_answers = []
        for var in self.answer_vars:
            user_answers.append(var.get())

        # ask before submitting if some questions are empty
        if "" in user_answers:
            ok = messagebox.askyesno("Not finished", "You didn't answer every question. Submit anyway?", parent=self.quiz_window)
            if not ok:
                return

        score = gemini_helper.calculate_score(self.quiz, user_answers)
        total = len(self.quiz)
        database.save_score(self.session_id, score, total)

        # results
        text = f"Your score: {score} / {total}\n\n"
        for i in range(total):
            q = self.quiz[i]
            if user_answers[i] == q["answer"]:
                result = "Correct!"
            else:
                result = "Wrong"
            text += f"{i + 1}. {q['question']}\n"
            text += f"   Your answer: {user_answers[i] or '(no answer)'}  -> {result}\n"
            text += f"   Correct answer: {q['answer']}\n\n"

        self.quiz_window.destroy()
        self.show(text)

    def handle_history(self):
        """history button (part 3)"""
        history = database.get_history()
        if len(history) == 0:
            self.show("Nothing saved yet.")
            return

        text = "MY HISTORY\n\n"
        for h in history:
            text += f"{h['date']} - {h['language']} / {h['topic']}\n"
            if len(h["scores"]) == 0:
                text += "   Quiz: not taken yet\n"
            for s in h["scores"]:
                text += f"   Quiz score: {s[0]} / {s[1]}\n"
            text += "   Words: "
            word_texts = []
            for w in h["words"]:
                word_texts.append(f"{w[0]} ({w[1]})")
            text += ", ".join(word_texts) + "\n\n"
        self.show(text)


if __name__ == "__main__":
    main_window = Window()
