# CIS 117 Final Project - Vocabulary Quest
# Name: Aung Myo Myat
# File: main.py
# Description: AI-powered vocabulary learning application.

import customtkinter as ctk
import json
import os
import threading

from tkinter import messagebox
from gemini_service import GeminiService
from database import (
    initialize_database,
    save_vocabulary,
    save_score,
    get_history
)


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class VocabularyFrame(ctk.CTkScrollableFrame):
    """Display vocabulary words in scrollable cards."""

    def __init__(self, master):
        """Initialize the scrollable vocabulary frame."""
        super().__init__(
            master,
            label_text="Vocabulary Words"
        )

        self.grid_columnconfigure(0, weight=1)
        self.cards = []

    def clear(self):
        """Remove all existing vocabulary cards."""
        for card in self.cards:
            card.destroy()

        self.cards.clear()

    def add_word(self, number, word):
        """Create a card for one vocabulary word."""

        card = ctk.CTkFrame(self, corner_radius=12)

        card.grid(
            row=len(self.cards),
            column=0,
            padx=10,
            pady=8,
            sticky="ew"
        )

        ctk.CTkLabel(
            card,
            text=f"{number}. {word['word']}",
            font=("Arial", 23, "bold"),
            text_color=("#145DA0", "#7DB7FF")
        ).pack(anchor="w", padx=15, pady=(12, 2))

        ctk.CTkLabel(
            card,
            text=f"English: {word['translation']}",
            font=("Arial", 16)
        ).pack(anchor="w", padx=15)

        ctk.CTkLabel(
            card,
            text=word["sentence"],
            font=("Arial", 15),
            wraplength=550,
            justify="left"
        ).pack(anchor="w", padx=15, pady=(10, 0))

        ctk.CTkLabel(
            card,
            text=word["sentence_translation"],
            text_color="gray",
            wraplength=550,
            justify="left"
        ).pack(anchor="w", padx=15, pady=(2, 12))

        self.cards.append(card)

    def display_words(self, vocabulary):
        """Display every word in the vocabulary list."""
        self.clear()

        for number, word in enumerate(vocabulary, 1):
            self.add_word(number, word)


class Window(ctk.CTk):
    """Main Vocabulary Quest application."""

    def __init__(self):
        """Initialize the window and application data."""
        super().__init__()

        self.title("Vocabulary Quest")
        self.geometry("1100x750")
        self.minsize(850, 650)

        self.vocabulary = []
        self.questions = []
        self.answers = []
        self.session_id = None
        self.busy = False

        initialize_database()

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            dialog = ctk.CTkInputDialog(
                text="Enter your Gemini API key:",
                title="Gemini API"
            )
            api_key = dialog.get_input()

        if not api_key or not api_key.strip():
            self.destroy()
            return

        self.gemini = GeminiService(api_key.strip())

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.create_sidebar()

        self.content = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.content.grid(
            row=0, column=1,
            padx=20, pady=20,
            sticky="nsew"
        )

        self.show_learning()

    def create_sidebar(self):
        """Create navigation and appearance controls."""

        sidebar = ctk.CTkFrame(
            self,
            width=210,
            corner_radius=0
        )
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)
        sidebar.grid_rowconfigure(6, weight=1)

        ctk.CTkLabel(
            sidebar,
            text="Vocabulary\nQuest",
            font=("Arial", 27, "bold")
        ).grid(row=0, column=0, padx=20, pady=30)

        buttons = [
            ("Learn Vocabulary", self.show_learning),
            ("Take a Quiz", self.start_quiz),
            ("Study History", self.show_history)
        ]

        self.navigation = []

        for row, (text, command) in enumerate(buttons, 1):
            button = ctk.CTkButton(
                sidebar,
                text=text,
                command=command,
                height=42
            )
            button.grid(
                row=row, column=0,
                padx=20, pady=8,
                sticky="ew"
            )
            self.navigation.append(button)

        ctk.CTkLabel(
            sidebar,
            text="Appearance"
        ).grid(row=7, column=0, pady=5)

        appearance = ctk.CTkOptionMenu(
            sidebar,
            values=["Dark", "Light", "System"],
            command=self.change_appearance
        )
        appearance.grid(
            row=8, column=0,
            padx=20, pady=10
        )
        appearance.set("Dark")

        ctk.CTkLabel(
            sidebar,
            text="CIS 117 Final Project\nAung Myo Myat",
            text_color="gray"
        ).grid(row=9, column=0, pady=20)

    def change_appearance(self, mode):
        """Change the application's appearance mode."""
        ctk.set_appearance_mode(mode.lower())

    def clear_content(self):
        """Remove widgets from the main content area."""
        for widget in self.content.winfo_children():
            widget.destroy()

    def heading(self, title, subtitle):
        """Display a page title and subtitle."""

        ctk.CTkLabel(
            self.content,
            text=title,
            font=("Arial", 30, "bold")
        ).pack(anchor="w", pady=(0, 5))

        ctk.CTkLabel(
            self.content,
            text=subtitle,
            text_color="gray",
            font=("Arial", 14)
        ).pack(anchor="w", pady=(0, 15))

    def show_learning(self):
        """Display language inputs and vocabulary cards."""

        self.clear_content()

        self.heading(
            "Learn New Words",
            "Explore languages with AI-powered vocabulary."
        )

        controls = ctk.CTkFrame(self.content)
        controls.pack(fill="x", pady=10)

        controls.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            controls, text="Language"
        ).grid(row=0, column=0, padx=15, pady=5)

        ctk.CTkLabel(
            controls, text="Topic"
        ).grid(row=0, column=1, padx=15, pady=5)

        self.language = ctk.CTkComboBox(
            controls,
            values=[
                "Spanish", "French", "Portuguese",
                "Japanese", "Korean", "German",
                "Italian", "Chinese", "Burmese"
            ]
        )
        self.language.grid(
            row=1, column=0,
            padx=15, pady=10, sticky="ew"
        )
        self.language.set("Spanish")

        self.topic = ctk.CTkComboBox(
            controls,
            values=[
                "Food", "Travel", "School",
                "Everyday Conversations",
                "Technology", "Sports"
            ]
        )
        self.topic.grid(
            row=1, column=1,
            padx=15, pady=10, sticky="ew"
        )
        self.topic.set("Food")

        self.generate_button = ctk.CTkButton(
            controls,
            text="Generate 10 Vocabulary Words",
            height=40,
            command=self.generate_words
        )
        self.generate_button.grid(
            row=2, column=0, columnspan=2,
            padx=15, pady=15, sticky="ew"
        )

        self.status = ctk.CTkLabel(
            self.content,
            text="Choose a language and topic to begin."
        )
        self.status.pack(pady=5)

        self.word_frame = VocabularyFrame(self.content)
        self.word_frame.pack(
            fill="both", expand=True, pady=10
        )

        if self.vocabulary:
            self.word_frame.display_words(self.vocabulary)
            self.language.set(self.current_language)
            self.topic.set(self.current_topic)

        self.quiz_button = ctk.CTkButton(
            self.content,
            text="Start Quiz",
            fg_color="#21865B",
            hover_color="#176440",
            height=40,
            command=self.start_quiz
        )
        self.quiz_button.pack(fill="x", pady=5)

    def set_busy(self, busy):
        """Enable or disable controls during API requests."""

        self.busy = busy
        state = "disabled" if busy else "normal"

        for button in self.navigation:
            button.configure(state=state)

        for name in ("generate_button", "quiz_button"):
            button = getattr(self, name, None)

            if button is not None and button.winfo_exists():
                button.configure(state=state)

    def run_background(self, task, callback):
        """Run an API request without freezing the GUI."""

        self.set_busy(True)

        def worker():
            """Execute the request and schedule its result."""
            try:
                result = task()
            except Exception as error:
                self.after(
                    0, self.handle_error, str(error)
                )
            else:
                self.after(
                    0, self.finish_request, callback, result
                )

        threading.Thread(
            target=worker, daemon=True
        ).start()

    def finish_request(self, callback, result):
        """Process a completed background request."""

        self.set_busy(False)

        try:
            callback(result)
        except Exception as error:
            self.handle_error(str(error))

    def handle_error(self, error):
        """Display an error without crashing the application."""

        self.set_busy(False)

        if hasattr(self, "status") and self.status.winfo_exists():
            self.status.configure(text="Request failed. Try again.")

        messagebox.showerror("Vocabulary Quest", error)

    def generate_words(self):
        """Request vocabulary for the selected language and topic."""

        language = self.language.get().strip()
        topic = self.topic.get().strip()

        if not language or not topic:
            messagebox.showwarning(
                "Missing information",
                "Please enter a language and topic."
            )
            return

        self.status.configure(
            text="Generating vocabulary with Gemini..."
        )

        self.run_background(
            lambda: self.gemini.generate_vocabulary(
                language, topic
            ),
            lambda words: self.display_vocabulary(
                words, language, topic
            )
        )

    def display_vocabulary(self, words, language, topic):
        """Save and display the generated vocabulary."""

        session_id = save_vocabulary(language, topic, words)

        self.vocabulary = words
        self.current_language = language
        self.current_topic = topic
        self.session_id = session_id

        self.word_frame.display_words(words)

        self.status.configure(
            text=f"10 {language} words about {topic} saved!"
        )

    def start_quiz(self):
        """Request a quiz based on the current vocabulary."""

        if not self.vocabulary:
            messagebox.showwarning(
                "No vocabulary",
                "Generate vocabulary before taking a quiz."
            )
            return

        self.clear_content()

        self.heading(
            "Take a Quiz",
            "Test your vocabulary knowledge."
        )

        self.status = ctk.CTkLabel(
            self.content,
            text="Generating five quiz questions..."
        )
        self.status.pack(pady=30)

        self.run_background(
            lambda: self.gemini.generate_quiz(
                self.vocabulary
            ),
            self.display_quiz
        )

    def display_quiz(self, questions):
        """Display multiple-choice questions and radio buttons."""

        self.questions = questions
        self.answers = []

        self.clear_content()

        self.heading(
            "Vocabulary Quiz",
            "Select one answer for every question."
        )

        quiz_frame = ctk.CTkScrollableFrame(
            self.content,
            label_text="5 Questions"
        )
        quiz_frame.pack(fill="both", expand=True)

        for number, question in enumerate(questions, 1):

            card = ctk.CTkFrame(
                quiz_frame, corner_radius=12
            )
            card.pack(fill="x", padx=10, pady=10)

            ctk.CTkLabel(
                card,
                text=f"{number}. {question['question']}",
                font=("Arial", 17, "bold"),
                wraplength=550,
                justify="left"
            ).pack(anchor="w", padx=15, pady=15)

            answer = ctk.StringVar(value="")
            self.answers.append(answer)

            for option in question["options"]:
                ctk.CTkRadioButton(
                    card,
                    text=option,
                    variable=answer,
                    value=option
                ).pack(anchor="w", padx=20, pady=8)

        ctk.CTkButton(
            self.content,
            text="Submit Answers",
            height=45,
            command=self.submit_quiz
        ).pack(fill="x", pady=15)

    def submit_quiz(self):
        """Calculate, save, and display the quiz score."""

        if any(not answer.get() for answer in self.answers):
            messagebox.showwarning(
                "Incomplete quiz",
                "Please answer all five questions."
            )
            return

        score = 0
        feedback = []

        for question, answer in zip(
            self.questions, self.answers
        ):
            selected = answer.get()
            correct = question["answer"]

            if selected == correct:
                score += 1

            feedback.append(
                (question["question"], selected, correct)
            )

        total = len(self.questions)

        try:
            save_score(self.session_id, score, total)
        except Exception as error:
            self.handle_error(str(error))
            return

        self.show_results(score, total, feedback)

    def show_results(self, score, total, feedback):
        """Display the final score and correct answers."""

        self.clear_content()

        self.heading(
            "Quiz Results",
            "Review your answers and track your progress."
        )

        percentage = score / total

        ctk.CTkLabel(
            self.content,
            text=f"{score} / {total}",
            font=("Arial", 50, "bold"),
            text_color="#38B879"
        ).pack(pady=10)

        ctk.CTkLabel(
            self.content,
            text=f"Final Score: {percentage:.0%}",
            font=("Arial", 20)
        ).pack(pady=5)

        progress = ctk.CTkProgressBar(self.content)
        progress.pack(fill="x", padx=30, pady=15)
        progress.set(percentage)

        results = ctk.CTkScrollableFrame(
            self.content,
            label_text="Answer Review"
        )
        results.pack(fill="both", expand=True)

        for number, item in enumerate(feedback, 1):
            question, selected, correct = item

            card = ctk.CTkFrame(results)
            card.pack(fill="x", padx=10, pady=8)

            color = (
                "#38B879"
                if selected == correct
                else "#E76B6B"
            )

            ctk.CTkLabel(
                card,
                text=f"{number}. {question}",
                wraplength=550,
                justify="left"
            ).pack(anchor="w", padx=15, pady=5)

            ctk.CTkLabel(
                card,
                text=f"Your answer: {selected}",
                text_color=color
            ).pack(anchor="w", padx=15)

            ctk.CTkLabel(
                card,
                text=f"Correct answer: {correct}"
            ).pack(anchor="w", padx=15, pady=5)

        ctk.CTkButton(
            self.content,
            text="View Study History",
            command=self.show_history
        ).pack(fill="x", pady=10)

    def show_history(self):
        """Retrieve and display saved SQLite study sessions."""

        self.clear_content()

        self.heading(
            "Study History",
            "Review your saved vocabulary and quiz scores."
        )

        history_frame = ctk.CTkScrollableFrame(
            self.content,
            label_text="Saved Sessions"
        )
        history_frame.pack(fill="both", expand=True)

        sessions = get_history()

        if not sessions:
            ctk.CTkLabel(
                history_frame,
                text="No saved study sessions yet."
            ).pack(pady=30)

        for session in sessions:
            card = ctk.CTkFrame(
                history_frame, corner_radius=12
            )
            card.pack(fill="x", padx=10, pady=10)

            ctk.CTkLabel(
                card,
                text=(
                    f"{session['language']} - "
                    f"{session['topic']}"
                ),
                font=("Arial", 21, "bold")
            ).pack(anchor="w", padx=15, pady=10)

            if session["score"] is None:
                score_text = "Quiz not completed"
            else:
                score_text = (
                    f"Score: {session['score']} / "
                    f"{session['total_questions']}"
                )

            ctk.CTkLabel(
                card,
                text=score_text
            ).pack(anchor="w", padx=15)

            ctk.CTkLabel(
                card,
                text=session["date"],
                text_color="gray"
            ).pack(anchor="w", padx=15, pady=5)

            ctk.CTkButton(
                card,
                text="Review Vocabulary",
                command=lambda s=session: self.review_session(s)
            ).pack(anchor="w", padx=15, pady=10)

    def review_session(self, session):
        """Load vocabulary from a previously saved session."""

        self.vocabulary = json.loads(session["vocabulary"])
        self.current_language = session["language"]
        self.current_topic = session["topic"]
        self.session_id = session["id"]

        self.show_learning()


if __name__ == "__main__":
    app = Window()

    if app.winfo_exists():
        app.mainloop()
