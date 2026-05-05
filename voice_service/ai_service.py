"""
AI Service for Personal Memory Organizer
Uses Groq API for natural language processing of memories and voice transcripts
"""

import requests
import json
from config import config
from typing import Optional, Dict, Any

class AIService:
    def __init__(self):
        self.api_key = config.GROQ_API_KEY
        self.base_url = "https://api.groq.com/openai/v1"
        self.model = "llama3-8b-8192"  # Fast and capable model

        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")

    def _make_request(self, messages: list, max_tokens: int = 1000) -> Optional[str]:
        """Make a request to Groq API"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        data = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": 0.7
        }

        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                return result["choices"][0]["message"]["content"]
            else:
                print(f"Groq API error: {response.status_code} - {response.text}")
                return None

        except Exception as e:
            print(f"Error calling Groq API: {e}")
            return None

    def summarize_memory(self, title: str, content: str) -> Optional[str]:
        """Generate a concise summary of a memory"""
        prompt = f"""Please provide a concise 2-3 sentence summary of this memory:

Title: {title}
Content: {content}

Summary:"""

        messages = [{"role": "user", "content": prompt}]
        return self._make_request(messages, max_tokens=200)

    def extract_keywords(self, text: str) -> Optional[str]:
        """Extract key topics and tags from text"""
        prompt = f"""Extract 3-5 key topics or tags from this text. Return them as a comma-separated list:

Text: {text}

Keywords:"""

        messages = [{"role": "user", "content": prompt}]
        return self._make_request(messages, max_tokens=100)

    def analyze_sentiment(self, text: str) -> Optional[str]:
        """Analyze the sentiment of the text"""
        prompt = f"""Analyze the sentiment of this text and respond with only one word: POSITIVE, NEGATIVE, or NEUTRAL.

Text: {text}

Sentiment:"""

        messages = [{"role": "user", "content": prompt}]
        return self._make_request(messages, max_tokens=20)

    def generate_memory_insights(self, memories: list) -> Optional[str]:
        """Generate insights from multiple memories"""
        memory_texts = "\n".join([f"- {m.get('title', '')}: {m.get('content', '')[:200]}" for m in memories])

        prompt = f"""Based on these memories, provide 2-3 insights about the person's life, interests, or patterns:

{memory_texts}

Insights:"""

        messages = [{"role": "user", "content": prompt}]
        return self._make_request(messages, max_tokens=300)

    def improve_memory_writing(self, content: str) -> Optional[str]:
        """Suggest improvements for memory writing"""
        prompt = f"""Review this memory content and suggest 1-2 specific improvements to make it more engaging or complete:

Content: {content}

Suggestions:"""

        messages = [{"role": "user", "content": prompt}]
        return self._make_request(messages, max_tokens=200)

# Global AI service instance
ai_service = AIService()