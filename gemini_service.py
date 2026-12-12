# CIS 117 Final Project - Vocabulary Quest
# Name: Aung Myo Myat
# File: gemini_service.py
# Description: Generate vocabulary and quizzes using Gemini.

import json
from google import genai


class GeminiService:
    """Communicate with the Gemini API."""

    def __init__(self, api_key):
        """Initialize the Gemini client."""
        self.client = genai.Client(api_key=api_key)
        self.model = "gemini-3.5-flash-lite"

    def generate_json(self, prompt):
        """Send a prompt and return the parsed JSON response."""
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config={"response_mime_type": "application/json"}
        )

        return json.loads(response.text)

    def generate_vocabulary(self, language, topic):
        """Generate exactly ten vocabulary words."""

        prompt = f"""
        Generate exactly 10 beginner vocabulary words
        in {language} related to {topic}.

        Return a JSON list of dictionaries.
        Each dictionary must contain:
        "word", "translation", "sentence",
        and "sentence_translation".

        All translations must be in English.
        """

        words = self.generate_json(prompt)

        if not isinstance(words, list) or len(words) != 10:
            raise ValueError("Expected exactly 10 words.")

        required = {
            "word", "translation",
            "sentence", "sentence_translation"
        }

        for word in words:
            if not isinstance(word, dict):
                raise ValueError("Invalid vocabulary format.")

            if not all(
                isinstance(word.get(key), str)
                and word[key].strip()
                for key in required
            ):
                raise ValueError("Missing vocabulary information.")

        return words

    def generate_quiz(self, vocabulary):
        """Generate five multiple-choice quiz questions."""

        prompt = f"""
        Create exactly five multiple-choice questions
        based only on this vocabulary:

        {json.dumps(vocabulary, ensure_ascii=False)}

        Return a JSON list of dictionaries.
        Each dictionary must contain:
        "question": question text,
        "options": a list of four distinct answer choices,
        "answer": the exact text of the correct option.

        Include translation and sentence questions.
        """

        questions = self.generate_json(prompt)

        if not isinstance(questions, list) or len(questions) != 5:
            raise ValueError("Expected exactly five questions.")

        for question in questions:
            if not isinstance(question, dict):
                raise ValueError("Invalid question format.")

            options = question.get("options")

            if (
                not isinstance(question.get("question"), str)
                or not isinstance(options, list)
                or len(options) != 4
                or not all(
                    isinstance(option, str) and option.strip()
                    for option in options
                )
                or len(set(options)) != 4
                or question.get("answer") not in options
            ):
                raise ValueError("Invalid quiz question.")

        return questions