"""
Interview Manager
Coordinates the interview process, questions, and responses
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import time

from .llm_client import LLMClient

logger = logging.getLogger(__name__)


class InterviewManager:
    """Manages the interview flow and question delivery"""

    def __init__(self, config: Dict[str, Any], questions_data: Dict[str, Any]):
        """
        Initialize interview manager

        Args:
            config: Configuration dictionary
            questions_data: Questions loaded from JSON
        """
        self.config = config
        self.questions_data = questions_data
        self.interview_config = config.get('interview', {})

        self.questions = questions_data.get('questions', [])
        self.introduction = questions_data.get('introduction', {})
        self.closing = questions_data.get('closing', {})
        self.llm_config = questions_data.get('llm_follow_up_config', {})

        # Initialize LLM client for follow-up questions
        self.llm_client = LLMClient(config)

        # Interview state
        self.current_question_index = 0
        self.asked_questions = []
        self.responses = []
        self.follow_up_count = {}

        logger.info(f"Interview manager initialized with {len(self.questions)} questions")

    async def start_interview(self, bot) -> bool:
        """
        Start the interview process

        Args:
            bot: TeamsBot instance

        Returns:
            True if interview started successfully
        """
        try:
            logger.info("Starting interview...")

            # Wait before starting
            delay = self.interview_config.get('auto_start_delay', 10)
            logger.info(f"Waiting {delay} seconds before starting interview...")
            await asyncio.sleep(delay)

            # Send introduction
            if self.introduction:
                greeting = self.introduction.get('greeting', '')
                if greeting:
                    await bot.send_message(greeting)
                    await asyncio.sleep(3)

                overview = self.introduction.get('overview', '')
                if overview:
                    await bot.send_message(overview)
                    await asyncio.sleep(5)

            logger.info("Interview introduction sent")
            return True

        except Exception as e:
            logger.error(f"Failed to start interview: {e}")
            return False

    async def ask_next_question(self, bot, previous_response: str = "") -> Optional[Dict[str, Any]]:
        """
        Ask the next question in the interview

        Args:
            bot: TeamsBot instance
            previous_response: Previous candidate response (for follow-ups)

        Returns:
            Question data dictionary
        """
        try:
            # Check if we should ask a follow-up question
            if previous_response and self._should_ask_follow_up():
                follow_up = await self._generate_follow_up(previous_response)
                if follow_up:
                    await bot.send_message(follow_up)
                    self._record_question(follow_up, is_follow_up=True)
                    return {
                        'question': follow_up,
                        'is_follow_up': True,
                        'original_index': self.current_question_index - 1
                    }

            # Check if there are more questions
            if self.current_question_index >= len(self.questions):
                logger.info("No more questions to ask")
                return None

            # Get next question
            question_data = self.questions[self.current_question_index]
            question_text = question_data['question']

            # Send the question
            await bot.send_message(question_text)
            logger.info(f"Asked question {self.current_question_index + 1}: {question_text[:50]}...")

            # Record the question
            self._record_question(question_text, question_data)

            # Increment index
            self.current_question_index += 1

            # Wait for response
            pause = self.interview_config.get('pause_between_questions', 5)
            await asyncio.sleep(pause)

            return question_data

        except Exception as e:
            logger.error(f"Failed to ask next question: {e}")
            return None

    def _should_ask_follow_up(self) -> bool:
        """Determine if a follow-up question should be asked"""
        if not self.llm_config.get('enabled', False):
            return False

        if self.current_question_index == 0:
            return False

        prev_question_idx = self.current_question_index - 1
        prev_question = self.questions[prev_question_idx] if prev_question_idx < len(self.questions) else None

        if not prev_question or not prev_question.get('follow_up_enabled', False):
            return False

        # Check follow-up count limit
        max_follow_ups = self.llm_config.get('max_follow_ups_per_question', 2)
        current_follow_ups = self.follow_up_count.get(prev_question_idx, 0)

        return current_follow_ups < max_follow_ups

    async def _generate_follow_up(self, response: str) -> Optional[str]:
        """Generate a follow-up question based on response"""
        try:
            prev_question_idx = self.current_question_index - 1
            if prev_question_idx < 0 or prev_question_idx >= len(self.questions):
                return None

            prev_question = self.questions[prev_question_idx]
            keywords = prev_question.get('keywords_to_probe', [])

            # Generate follow-up using LLM
            follow_up = self.llm_client.generate_follow_up_question(
                original_question=prev_question['question'],
                candidate_response=response,
                keywords=keywords
            )

            if follow_up:
                # Update follow-up count
                self.follow_up_count[prev_question_idx] = self.follow_up_count.get(prev_question_idx, 0) + 1
                logger.info(f"Generated follow-up question: {follow_up[:50]}...")

            return follow_up

        except Exception as e:
            logger.error(f"Failed to generate follow-up: {e}")
            return None

    def _record_question(self, question: str, question_data: Dict[str, Any] = None, is_follow_up: bool = False):
        """Record a question that was asked"""
        record = {
            'question': question,
            'timestamp': datetime.now().isoformat(),
            'is_follow_up': is_follow_up
        }

        if question_data:
            record['category'] = question_data.get('category', 'unknown')
            record['question_id'] = question_data.get('id', '')

        self.asked_questions.append(record)
        logger.debug(f"Recorded question: {question[:50]}...")

    def record_response(self, response: str, question_index: int = None):
        """
        Record a candidate's response

        Args:
            response: Response text
            question_index: Index of the question being answered
        """
        if question_index is None:
            question_index = self.current_question_index - 1

        record = {
            'question_index': question_index,
            'response': response,
            'timestamp': datetime.now().isoformat()
        }

        self.responses.append(record)
        logger.info(f"Recorded response for question {question_index}: {len(response)} characters")

    async def end_interview(self, bot) -> bool:
        """
        End the interview with closing remarks

        Args:
            bot: TeamsBot instance

        Returns:
            True if ended successfully
        """
        try:
            logger.info("Ending interview...")

            # Send closing message
            if self.closing:
                message = self.closing.get('message', 'Thank you for your time today.')
                await bot.send_message(message)
                await asyncio.sleep(3)

                next_steps = self.closing.get('next_steps', '')
                if next_steps:
                    await bot.send_message(next_steps)
                    await asyncio.sleep(2)

            logger.info("Interview closing sent")
            return True

        except Exception as e:
            logger.error(f"Failed to end interview: {e}")
            return False

    def get_interview_summary(self) -> Dict[str, Any]:
        """
        Get summary of the interview

        Returns:
            Summary dictionary
        """
        return {
            'total_questions': len(self.questions),
            'questions_asked': len(self.asked_questions),
            'responses_recorded': len(self.responses),
            'follow_ups_asked': sum(self.follow_up_count.values()),
            'questions': self.asked_questions,
            'responses': self.responses
        }

    def is_interview_complete(self) -> bool:
        """Check if all questions have been asked"""
        return self.current_question_index >= len(self.questions)
