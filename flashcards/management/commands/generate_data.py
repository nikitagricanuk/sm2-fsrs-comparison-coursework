import os
import json
import requests

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User

from flashcards.models import (
    Discipline,
    Group,
    Deck,
    Flashcard,
    Test,
    Question,
    Answer,
)


API_URL = "https://api.deepseek.com/chat/completions"
API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")


def deepseek_chat(messages, model="deepseek-chat", temperature=0.8):
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
    }
    resp = requests.post(API_URL, headers=headers, json=payload, timeout=120)
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def deepseek_json(prompt, count=10):
    system = "You return only valid JSON. No extra text."
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": prompt},
    ]
    content = deepseek_chat(messages)
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        start = content.find("[")
        end = content.rfind("]")
        data = json.loads(content[start:end+1])
    return data


class Command(BaseCommand):
    def handle(self, *args, **options):
        if not API_KEY:
            self.stderr.write("DEEPSEEK_API_KEY is not set")
            return

        user = User.objects.first()

        # Groups
        groups_data = deepseek_json(
            "Generate 10 Russian university student groups. Return JSON array of objects with fields: name, year. Year is 1-4. Name max 100 chars.",
            count=10
        )
        groups = [
            Group.objects.create(name=g["name"], year=int(g["year"]))
            for g in groups_data
        ]
        self.stdout.write(f"Created {len(groups)} groups")

        # Disciplines
        disc_data = deepseek_json(
            "Generate 10 academic disciplines in Russian. Return JSON array of objects with fields: name, description. Name max 100 chars.",
            count=10
        )
        disciplines = []
        for d in disc_data:
            disc = Discipline.objects.create(
                name=d["name"],
                description=d.get("description", ""),
                teacher=user,
            )
            disc.groups.set(groups[:3])
            disciplines.append(disc)
        self.stdout.write(f"Created {len(disciplines)} disciplines")

        # Decks
        for disc in disciplines:
            decks_data = deepseek_json(
                f"For discipline '{disc.name}' generate 3 decks. Return JSON array of objects with fields: title, description. Title max 100 chars.",
                count=3
            )
            for d in decks_data:
                deck = Deck.objects.create(
                    title=d["title"],
                    description=d.get("description", ""),
                    discipline=disc,
                )
                cards_data = deepseek_json(
                    f"For deck '{deck.title}' generate 10 flashcards. Return JSON array of objects with fields: front, back. Front and back max 100 chars each.",
                    count=10
                )
                objs = [Flashcard(front=c["front"], back=c["back"], deck=deck) for c in cards_data]
                Flashcard.objects.bulk_create(objs)
        self.stdout.write("Created decks and flashcards")

        # Tests
        for disc in disciplines:
            tests_data = deepseek_json(
                f"For discipline '{disc.name}' generate 2 tests. Return JSON array of objects with fields: name, description. Name max 100 chars.",
                count=2
            )
            for t in tests_data:
                test = Test.objects.create(
                    name=t["name"],
                    description=t.get("description", ""),
                    discipline=disc,
                )
                questions_data = deepseek_json(
                    f"For test '{test.name}' generate 5 questions. Return JSON array of objects with fields: text, answers. answers is array of 4 objects with fields: text, is_correct bool. Question text max 500 chars, answer text max 200 chars.",
                    count=5
                )
                for q in questions_data:
                    question = Question.objects.create(text=q["text"], test=test)
                    answers = [
                        Answer(question=question, text=a["text"], is_correct=bool(a["is_correct"]))
                        for a in q.get("answers", [])
                    ]
                    Answer.objects.bulk_create(answers)
        self.stdout.write(self.style.SUCCESS("Data generation complete"))
