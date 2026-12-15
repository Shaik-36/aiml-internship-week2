"""Deciding a ticket's category and priority.

Three ways to do it, chosen by the TRIAGE_MODE environment variable:

    rules   keyword matching. No training, no key, no network. The baseline.
    model   a scikit-learn classifier trained on backend/app/seed_data.py.
            No key and no network, but it has to learn first.
    llm     ask a hosted model. Needs GROQ_API_KEY. Falls back to rules
            if the key is missing, so the app never breaks for want of one.

Option C picks one of model or llm. Option D measures whichever was picked
against the held out tickets, which is the only way to know if it helps.
"""
import os
import re
from typing import Protocol

from .seed_data import TRAINING, CATEGORIES

URGENT_WORDS = re.compile(
    r"\b(cannot|can't|locked|down|crash|crashes|urgent|broken|fails|failed|"
    r"error|lost|double|twice|wrong|never)\b",
    re.IGNORECASE,
)

RULES = {
    "billing": ["invoice", "charge", "charged", "refund", "payment", "card", "vat",
                "receipt", "subscription", "price", "billed", "billing", "credit",
                "currency", "discount", "plan"],
    "access":  ["log in", "login", "password", "sign in", "two factor", "2fa",
                "locked", "sso", "okta", "saml", "invite", "permission", "session",
                "account", "admin", "email address", "magic link"],
    "bug":     ["empty", "blank", "crash", "error", "fails", "broken", "duplicate",
                "overlap", "freeze", "freezes", "500", "does not work", "no results",
                "out by", "resets"],
    "feature": ["please add", "would like", "could you add", "feature", "it would help",
                "we need", "can we get", "support for", "integration", "shortcuts",
                "templates", "webhooks"],
    "howto":   ["how do i", "how to", "where is", "where are", "where do i",
                "what do", "what browsers", "is there a way", "how long", "can two"],
}

VALID_PRIORITIES = ("low", "medium", "high")


class Triager(Protocol):
    name: str

    def categorise(self, title: str, body: str) -> str: ...


def guess_priority(title: str, body: str, category: str) -> str:
    """Priority is a rule for every mode. It is deliberately simple and
    deliberately imperfect, because Option D has to find something to fix."""
    text = f"{title} {body}"
    hits = len(URGENT_WORDS.findall(text))
    if category == "access" and hits:
        return "high"
    if hits >= 2:
        return "high"
    if category in ("feature", "howto"):
        return "low"
    return "medium" if hits else "low"


class RulesTriager:
    name = "rules"

    def categorise(self, title: str, body: str) -> str:
        text = f"{title} {body}".lower()
        scores = {c: sum(1 for w in words if w in text) for c, words in RULES.items()}
        best = max(scores, key=lambda c: scores[c])
        return best if scores[best] else "unsorted"


class ModelTriager:
    """TF-IDF plus logistic regression. Small, fast, and offline."""

    name = "model"

    def __init__(self):
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import make_pipeline

        self.pipeline = make_pipeline(
            TfidfVectorizer(
                analyzer="char_wb",
                ngram_range=(3, 5),
                sublinear_tf=True,
                min_df=1,
            ),
            LogisticRegression(max_iter=1000, C=1.0),
        )
        x = [f"{t} {b}" for t, b, _ in TRAINING]
        y = [c for _, _, c in TRAINING]
        self.pipeline.fit(x, y)

    def categorise(self, title: str, body: str) -> str:
        return str(self.pipeline.predict([f"{title} {body}"])[0])


class LlmTriager:
    """Groq's free tier. The key never appears in this file or in git."""

    name = "llm"
    MODEL = "openai/gpt-oss-120b"

    def __init__(self, api_key: str):
        self.api_key = api_key

    def categorise(self, title: str, body: str) -> str:
        import httpx

        prompt = (
            "Put this support ticket in exactly one category.\n"
            f"Categories: {', '.join(CATEGORIES)}.\n"
            "Reply with the category word and nothing else.\n\n"
            f"Title: {title}\nBody: {body}"
        )
        response = httpx.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={"model": self.MODEL,
                  "messages": [{"role": "user", "content": prompt}],
                  "temperature": 0, "max_tokens": 10},
            timeout=20.0,
        )
        response.raise_for_status()
        answer = response.json()["choices"][0]["message"]["content"].strip().lower()
        # A model can say anything. Never trust it straight into the database.
        for category in CATEGORIES:
            if category in answer:
                return category
        return "unsorted"


def build_triager() -> Triager:
    mode = os.environ.get("TRIAGE_MODE", "rules").lower()
    if mode == "model":
        return ModelTriager()
    if mode == "llm":
        key = os.environ.get("GROQ_API_KEY", "").strip()
        if not key:
            print("TRIAGE_MODE=llm but GROQ_API_KEY is not set. Using rules instead.")
            return RulesTriager()
        return LlmTriager(key)
    return RulesTriager()
