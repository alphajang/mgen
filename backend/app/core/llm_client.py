"""
LLM client for story generation and optimization.
Supports multiple LLM providers (Gemini, OpenAI GPT).
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class LLMClient(ABC):
    """
    Abstract base class for LLM providers.
    All LLM clients must implement this interface.
    """
    
    @abstractmethod
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """
        Generate text response from LLM.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens to generate
            **kwargs: Additional provider-specific parameters
            
        Returns:
            Generated text response
        """
        pass


class GeminiClient(LLMClient):
    """
    Google Gemini LLM client implementation.
    """
    
    def __init__(self, api_key: str, model: str = "gemini-pro"):
        """
        Initialize Gemini client.
        
        Args:
            api_key: Google API key
            model: Model name (default: gemini-pro)
        """
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(model)
            self.api_key = api_key
            logger.info(f"Initialized GeminiClient with model: {model}")
        except ImportError:
            raise ImportError("google-generativeai package not installed. Install with: pip install google-generativeai")
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """
        Generate text using Gemini API.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt (prepended to prompt)
            temperature: Sampling temperature
            max_tokens: Maximum tokens (not directly supported, uses max_output_tokens)
            **kwargs: Additional parameters
            
        Returns:
            Generated text response
        """
        try:
            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"
            
            generation_config = {
                "temperature": temperature,
            }
            if max_tokens:
                generation_config["max_output_tokens"] = max_tokens
            
            response = self.model.generate_content(
                full_prompt,
                generation_config=generation_config
            )
            
            return response.text
        except Exception as e:
            logger.error(f"Error generating text with Gemini: {e}")
            raise


class OpenAIClient(LLMClient):
    """
    OpenAI GPT LLM client implementation.
    """
    
    def __init__(self, api_key: str, model: str = "gpt-4", base_url: str = "https://api.openai.com/v1"):
        """
        Initialize OpenAI client.
        
        Args:
            api_key: OpenAI API key
            model: Model name (default: gpt-4)
            base_url: API base URL (default: OpenAI official endpoint)
        """
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=api_key, base_url=base_url)
            self.model = model
            logger.info(f"Initialized OpenAIClient with model: {model}")
        except ImportError:
            raise ImportError("openai package not installed. Install with: pip install openai")
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """
        Generate text using OpenAI API.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            **kwargs: Additional parameters
            
        Returns:
            Generated text response
        """
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                **kwargs
            )
            
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Error generating text with OpenAI: {e}")
            raise


def create_llm_client(provider: str, **kwargs) -> LLMClient:
    """
    Factory function to create appropriate LLM client instance.
    
    Args:
        provider: Provider name ('gemini', 'openai')
        **kwargs: Provider-specific configuration
        
    Returns:
        LLMClient instance
        
    Raises:
        ValueError: If provider is not supported
    """
    if provider == "gemini":
        return GeminiClient(**kwargs)
    elif provider == "openai":
        return OpenAIClient(**kwargs)
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")


class StoryOptimizer:
    """
    High-level interface for story optimization using LLM.
    """
    
    def __init__(self, llm_client: LLMClient):
        """
        Initialize story optimizer.
        
        Args:
            llm_client: LLM client instance
        """
        self.llm_client = llm_client
    
    def optimize_background(self, background: str) -> List[str]:
        """
        Generate multiple optimized background options from short description.
        
        Args:
            background: Short background description
            
        Returns:
            List of 3 optimized background options
        """
        system_prompt = """You are a creative writing assistant specializing in manga and comic story development.
Generate detailed, engaging story backgrounds that expand on brief descriptions."""
        
        prompt = f"""Given this brief background: "{background}"

Generate 3 detailed, distinct story background options. Each should be:
- Rich in detail and atmosphere
- Suitable for visual storytelling
- Include character dynamics and setting
- Be 2-3 paragraphs long

Format as a numbered list (1., 2., 3.)."""
        
        response = self.llm_client.generate(prompt, system_prompt=system_prompt, temperature=0.8)
        
        # Parse response into list
        options = []
        for line in response.split('\n'):
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith('-')):
                # Remove numbering
                clean_line = line.lstrip('0123456789.-) ').strip()
                if clean_line:
                    options.append(clean_line)
        
        # If parsing failed, split by paragraphs
        if len(options) < 3:
            paragraphs = [p.strip() for p in response.split('\n\n') if p.strip()]
            options = paragraphs[:3]
        
        # Ensure we have exactly 3 options
        while len(options) < 3:
            options.append(options[-1] if options else background)
        
        return options[:3]
    
    def generate_interview_questions(self, optimized_background: str) -> List[Dict[str, str]]:
        """
        Generate follow-up interview questions based on optimized background.
        
        Args:
            optimized_background: Optimized background text
            
        Returns:
            List of question dictionaries with 'id' and 'question' keys
        """
        system_prompt = """You are a creative consultant helping develop manga stories.
Generate relevant follow-up questions to refine the story concept."""
        
        prompt = f"""Based on this story background:
{optimized_background}

Generate 3-5 follow-up questions to refine the story. Focus on:
- Content rating/preferences (adult content, themes)
- Visual style preferences
- Character traits and relationships
- Story pacing and tone

Format each question on a new line, numbered."""
        
        response = self.llm_client.generate(prompt, system_prompt=system_prompt, temperature=0.7)
        
        questions = []
        for i, line in enumerate(response.split('\n'), 1):
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith('-')):
                clean_line = line.lstrip('0123456789.-) ').strip()
                if clean_line:
                    questions.append({
                        "id": f"q{i}",
                        "question": clean_line
                    })
        
        # Ensure we have at least 3 questions
        default_questions = [
            {"id": "q1", "question": "Is this story intended for adult audiences?"},
            {"id": "q2", "question": "What visual style do you prefer? (realistic, anime, etc.)"},
            {"id": "q3", "question": "What is the overall tone? (romantic, dramatic, comedic, etc.)"}
        ]
        
        return questions[:5] if questions else default_questions
    
    def generate_story_bible(
        self,
        optimized_background: str,
        answers: List[Dict[str, str]],
        trigger_word: str
    ) -> str:
        """
        Generate final story bible from optimized background and answers.
        
        Args:
            optimized_background: Selected optimized background
            answers: List of question-answer pairs
            trigger_word: Character trigger word
            
        Returns:
            Complete story bible text
        """
        system_prompt = """You are a professional manga story developer.
Create comprehensive story bibles that serve as the foundation for visual storytelling."""
        
        answers_text = "\n".join([f"Q: {a.get('question', '')}\nA: {a.get('answer', '')}" for a in answers])
        
        prompt = f"""Create a comprehensive story bible based on:

Background:
{optimized_background}

Q&A:
{answers_text}

Character Trigger Word: {trigger_word}

The story bible should include:
- Detailed story synopsis
- Character descriptions and relationships
- Setting and world-building details
- Visual style guidelines
- Key themes and motifs
- Story structure outline

Make it detailed and suitable for generating a visual storyboard."""
        
        response = self.llm_client.generate(prompt, system_prompt=system_prompt, temperature=0.7, max_tokens=2000)
        return response
    
    def generate_storyboard(
        self,
        story_bible: str,
        trigger_word: str,
        num_pages: int = 30
    ) -> List[Dict[str, Any]]:
        """
        Generate storyboard JSON from story bible.
        
        Args:
            story_bible: Complete story bible
            trigger_word: Character trigger word
            num_pages: Number of pages to generate
            
        Returns:
            List of storyboard item dictionaries
        """
        system_prompt = """You are a manga storyboard artist.
Generate detailed storyboard frames in JSON format."""
        
        prompt = f"""Based on this story bible:
{story_bible}

Generate a storyboard with {num_pages} frames. Each frame should have:
- page: page number
- shot_type: shot type (close-up, medium, wide, etc.)
- prompt: detailed image generation prompt (include trigger word "{trigger_word}")
- dialogue: dialogue text (if any)

Return ONLY valid JSON array format:
[
  {{
    "page": 1,
    "shot_type": "wide",
    "prompt": "...",
    "dialogue": "..."
  }},
  ...
]"""
        
        response = self.llm_client.generate(prompt, system_prompt=system_prompt, temperature=0.8)
        
        # Extract JSON from response
        import json
        import re
        
        # Try to find JSON array in response
        json_match = re.search(r'\[.*\]', response, re.DOTALL)
        if json_match:
            try:
                storyboard = json.loads(json_match.group())
                return storyboard
            except json.JSONDecodeError:
                logger.warning("Failed to parse JSON from LLM response")
        
        # Fallback: return empty storyboard
        return []
