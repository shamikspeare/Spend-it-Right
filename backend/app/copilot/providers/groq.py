"""Groq with GPT-OSS 120B. Follows our JSON schema exactly (strict mode). https://console.groq.com/docs/structured-outputs"""
from app import config
from .openai_style import OpenAIStyle
def make():return OpenAIStyle('Groq','https://api.groq.com/openai/v1',config.GROQ_API_KEY,config.LLM_MODEL,config.LLM_WAIT,dict(reasoning_effort='low',include_reasoning=False))
