"""
LLM Client
Handles interactions with Large Language Models for follow-up questions
"""

import logging
from typing import Optional, Dict, Any
from anthropic import Anthropic
from openai import OpenAI

logger = logging.getLogger(__name__)


class LLMClient:
    """Client for interacting with LLMs (Claude, GPT)"""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize LLM client

        Args:
            config: Configuration dictionary
        """
        self.config = config
        llm_config = config.get('llm', {})

        self.anthropic_key = llm_config.get('anthropic_api_key', '')
        self.claude_model = llm_config.get('claude_model', 'claude-3-5-sonnet-20241022')

        self.openai_key = llm_config.get('openai_api_key', '')
        self.openai_model = llm_config.get('openai_model', 'gpt-4-turbo-preview')

        # Initialize clients
        self.anthropic_client = None
        self.openai_client = None

        if self.anthropic_key:
            try:
                self.anthropic_client = Anthropic(api_key=self.anthropic_key)
                logger.info("Anthropic client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Anthropic client: {e}")

        if self.openai_key:
            try:
                self.openai_client = OpenAI(api_key=self.openai_key)
                logger.info("OpenAI client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI client: {e}")

        # Prefer Anthropic if available
        self.default_provider = 'anthropic' if self.anthropic_client else 'openai' if self.openai_client else None

        if not self.default_provider:
            logger.warning("No LLM provider configured. Follow-up questions will not be available.")

    def generate_follow_up_question(
        self,
        original_question: str,
        candidate_response: str,
        keywords: list = None,
        context: str = ""
    ) -> Optional[str]:
        """
        Generate a follow-up question based on candidate's response

        Args:
            original_question: The original interview question
            candidate_response: Candidate's answer
            keywords: Keywords to focus on
            context: Additional context

        Returns:
            Follow-up question string
        """
        if not self.default_provider:
            logger.warning("No LLM provider available")
            return None

        try:
            # Build the prompt
            prompt = self._build_follow_up_prompt(
                original_question,
                candidate_response,
                keywords,
                context
            )

            # Generate using the available provider
            if self.default_provider == 'anthropic':
                return self._generate_with_claude(prompt)
            elif self.default_provider == 'openai':
                return self._generate_with_gpt(prompt)

        except Exception as e:
            logger.error(f"Failed to generate follow-up question: {e}")
            return None

    def _build_follow_up_prompt(
        self,
        original_question: str,
        candidate_response: str,
        keywords: list = None,
        context: str = ""
    ) -> str:
        """Build the prompt for generating follow-up questions"""
        keywords_str = ", ".join(keywords) if keywords else "technical depth and clarity"

        prompt = f"""You are an expert technical interviewer. Based on the candidate's response, generate ONE thoughtful follow-up question to dive deeper into their answer.

Original Question: {original_question}

Candidate's Response: {candidate_response}

Focus Areas: {keywords_str}

{f"Additional Context: {context}" if context else ""}

Guidelines:
1. The follow-up should be natural and conversational
2. Probe for technical depth, design decisions, or specific examples
3. Keep it concise (1-2 sentences maximum)
4. Make it specific to their response, not a generic question
5. Don't repeat what they already explained

Generate only the follow-up question, nothing else:"""

        return prompt

    def _generate_with_claude(self, prompt: str) -> Optional[str]:
        """Generate using Claude (Anthropic)"""
        try:
            response = self.anthropic_client.messages.create(
                model=self.claude_model,
                max_tokens=200,
                temperature=0.7,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            follow_up = response.content[0].text.strip()
            logger.info(f"Generated follow-up question with Claude: {follow_up[:50]}...")
            return follow_up

        except Exception as e:
            logger.error(f"Claude API error: {e}")
            return None

    def _generate_with_gpt(self, prompt: str) -> Optional[str]:
        """Generate using GPT (OpenAI)"""
        try:
            response = self.openai_client.chat.completions.create(
                model=self.openai_model,
                max_tokens=200,
                temperature=0.7,
                messages=[
                    {"role": "system", "content": "You are an expert technical interviewer."},
                    {"role": "user", "content": prompt}
                ]
            )

            follow_up = response.choices[0].message.content.strip()
            logger.info(f"Generated follow-up question with GPT: {follow_up[:50]}...")
            return follow_up

        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return None

    def generate_interview_summary(self, transcript: str, questions: list) -> Optional[str]:
        """
        Generate a summary of the interview

        Args:
            transcript: Full interview transcript
            questions: List of questions asked

        Returns:
            Summary text
        """
        if not self.default_provider:
            logger.warning("No LLM provider available")
            return None

        try:
            prompt = f"""You are an expert interviewer. Analyze this interview and provide a comprehensive summary.

Questions Asked:
{chr(10).join(f"{i+1}. {q}" for i, q in enumerate(questions))}

Full Transcript:
{transcript[:4000]}  # Limit to avoid token limits

Provide a summary including:
1. Overall assessment of the candidate
2. Key strengths demonstrated
3. Areas of concern or weakness
4. Technical depth and expertise
5. Communication skills
6. Recommendation (Strong Hire / Hire / Maybe / No Hire)

Format your response as a professional interview summary:"""

            if self.default_provider == 'anthropic':
                response = self.anthropic_client.messages.create(
                    model=self.claude_model,
                    max_tokens=1000,
                    temperature=0.5,
                    messages=[{"role": "user", "content": prompt}]
                )
                summary = response.content[0].text.strip()

            elif self.default_provider == 'openai':
                response = self.openai_client.chat.completions.create(
                    model=self.openai_model,
                    max_tokens=1000,
                    temperature=0.5,
                    messages=[
                        {"role": "system", "content": "You are an expert interviewer."},
                        {"role": "user", "content": prompt}
                    ]
                )
                summary = response.choices[0].message.content.strip()

            logger.info("Generated interview summary")
            return summary

        except Exception as e:
            logger.error(f"Failed to generate summary: {e}")
            return None
