"""
Database Manager
Handles storage of interview data, transcripts, and reports
"""

import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
import json
import sqlite3
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, JSON, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

logger = logging.getLogger(__name__)

Base = declarative_base()


class InterviewSession(Base):
    """SQLAlchemy model for interview sessions"""
    __tablename__ = 'interview_sessions'

    id = Column(Integer, primary_key=True)
    session_id = Column(String(100), unique=True, nullable=False)
    meeting_link = Column(String(500))
    start_time = Column(DateTime)
    end_time = Column(DateTime)
    duration_seconds = Column(Float)
    status = Column(String(50))  # scheduled, in_progress, completed, failed
    metadata = Column(JSON)


class Question(Base):
    """SQLAlchemy model for questions asked"""
    __tablename__ = 'questions'

    id = Column(Integer, primary_key=True)
    session_id = Column(String(100), nullable=False)
    question_id = Column(String(50))
    question_text = Column(Text, nullable=False)
    category = Column(String(50))
    is_follow_up = Column(Integer, default=0)  # 0 = False, 1 = True
    timestamp = Column(DateTime)
    metadata = Column(JSON)


class Response(Base):
    """SQLAlchemy model for candidate responses"""
    __tablename__ = 'responses'

    id = Column(Integer, primary_key=True)
    session_id = Column(String(100), nullable=False)
    question_id = Column(Integer)
    response_text = Column(Text)
    timestamp = Column(DateTime)
    duration_seconds = Column(Float)


class Transcript(Base):
    """SQLAlchemy model for transcripts"""
    __tablename__ = 'transcripts'

    id = Column(Integer, primary_key=True)
    session_id = Column(String(100), nullable=False)
    audio_file_path = Column(String(500))
    transcript_file_path = Column(String(500))
    language = Column(String(10))
    full_text = Column(Text)
    segments_count = Column(Integer)
    created_at = Column(DateTime)


class Report(Base):
    """SQLAlchemy model for interview reports"""
    __tablename__ = 'reports'

    id = Column(Integer, primary_key=True)
    session_id = Column(String(100), nullable=False)
    report_type = Column(String(50))  # summary, evaluation, transcript
    content = Column(Text)
    file_path = Column(String(500))
    created_at = Column(DateTime)


class Database:
    """Manages database operations for interview data"""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize database

        Args:
            config: Configuration dictionary
        """
        self.config = config
        storage_config = config.get('storage', {})

        self.db_type = storage_config.get('type', 'sqlite')
        self.db_path = storage_config.get('db_path', './data/interviews.db')

        # Initialize database
        self.engine = None
        self.Session = None
        self._initialize_database()

        logger.info(f"Database initialized: {self.db_type}")

    def _initialize_database(self):
        """Initialize database connection and create tables"""
        try:
            if self.db_type == 'sqlite':
                # Ensure directory exists
                db_file = Path(self.db_path)
                db_file.parent.mkdir(parents=True, exist_ok=True)

                # Create engine
                self.engine = create_engine(f'sqlite:///{self.db_path}')

            elif self.db_type == 'mongodb':
                logger.warning("MongoDB support is limited in this implementation")
                # For MongoDB, you would use pymongo separately
                return

            # Create tables
            Base.metadata.create_all(self.engine)

            # Create session factory
            self.Session = sessionmaker(bind=self.engine)

            logger.info("Database tables created successfully")

        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")

    def create_session(self, session_id: str, meeting_link: str, metadata: Dict[str, Any] = None) -> bool:
        """
        Create a new interview session record

        Args:
            session_id: Unique session identifier
            meeting_link: Teams meeting URL
            metadata: Additional metadata

        Returns:
            True if successful
        """
        try:
            session = self.Session()

            interview_session = InterviewSession(
                session_id=session_id,
                meeting_link=meeting_link,
                start_time=datetime.now(),
                status='in_progress',
                metadata=metadata or {}
            )

            session.add(interview_session)
            session.commit()
            session.close()

            logger.info(f"Created session record: {session_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to create session: {e}")
            return False

    def update_session(self, session_id: str, **kwargs) -> bool:
        """
        Update session record

        Args:
            session_id: Session identifier
            **kwargs: Fields to update

        Returns:
            True if successful
        """
        try:
            session = self.Session()

            interview_session = session.query(InterviewSession).filter_by(session_id=session_id).first()

            if not interview_session:
                logger.error(f"Session not found: {session_id}")
                return False

            for key, value in kwargs.items():
                if hasattr(interview_session, key):
                    setattr(interview_session, key, value)

            session.commit()
            session.close()

            logger.info(f"Updated session: {session_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to update session: {e}")
            return False

    def save_question(self, session_id: str, question_data: Dict[str, Any]) -> bool:
        """
        Save a question record

        Args:
            session_id: Session identifier
            question_data: Question data dictionary

        Returns:
            True if successful
        """
        try:
            session = self.Session()

            question = Question(
                session_id=session_id,
                question_id=question_data.get('question_id', ''),
                question_text=question_data.get('question', ''),
                category=question_data.get('category', ''),
                is_follow_up=1 if question_data.get('is_follow_up', False) else 0,
                timestamp=datetime.fromisoformat(question_data.get('timestamp', datetime.now().isoformat())),
                metadata=question_data
            )

            session.add(question)
            session.commit()
            session.close()

            logger.debug(f"Saved question: {question_data.get('question', '')[:50]}...")
            return True

        except Exception as e:
            logger.error(f"Failed to save question: {e}")
            return False

    def save_transcript(self, session_id: str, transcript_data: Dict[str, Any]) -> bool:
        """
        Save transcript record

        Args:
            session_id: Session identifier
            transcript_data: Transcript data dictionary

        Returns:
            True if successful
        """
        try:
            session = self.Session()

            transcript = Transcript(
                session_id=session_id,
                audio_file_path=transcript_data.get('audio_file', ''),
                language=transcript_data.get('language', 'en'),
                full_text=transcript_data.get('full_text', ''),
                segments_count=len(transcript_data.get('segments', [])),
                created_at=datetime.now()
            )

            session.add(transcript)
            session.commit()
            session.close()

            logger.info(f"Saved transcript for session: {session_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to save transcript: {e}")
            return False

    def save_report(self, session_id: str, report_type: str, content: str, file_path: str = None) -> bool:
        """
        Save a report

        Args:
            session_id: Session identifier
            report_type: Type of report
            content: Report content
            file_path: Path to report file

        Returns:
            True if successful
        """
        try:
            session = self.Session()

            report = Report(
                session_id=session_id,
                report_type=report_type,
                content=content,
                file_path=file_path or '',
                created_at=datetime.now()
            )

            session.add(report)
            session.commit()
            session.close()

            logger.info(f"Saved report: {report_type} for session {session_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to save report: {e}")
            return False

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get session data

        Args:
            session_id: Session identifier

        Returns:
            Session data dictionary
        """
        try:
            session = self.Session()
            interview_session = session.query(InterviewSession).filter_by(session_id=session_id).first()

            if not interview_session:
                return None

            data = {
                'session_id': interview_session.session_id,
                'meeting_link': interview_session.meeting_link,
                'start_time': interview_session.start_time.isoformat() if interview_session.start_time else None,
                'end_time': interview_session.end_time.isoformat() if interview_session.end_time else None,
                'duration_seconds': interview_session.duration_seconds,
                'status': interview_session.status,
                'metadata': interview_session.metadata
            }

            session.close()
            return data

        except Exception as e:
            logger.error(f"Failed to get session: {e}")
            return None

    def get_session_questions(self, session_id: str) -> List[Dict[str, Any]]:
        """
        Get all questions for a session

        Args:
            session_id: Session identifier

        Returns:
            List of question dictionaries
        """
        try:
            session = self.Session()
            questions = session.query(Question).filter_by(session_id=session_id).all()

            questions_list = []
            for q in questions:
                questions_list.append({
                    'question_id': q.question_id,
                    'question_text': q.question_text,
                    'category': q.category,
                    'is_follow_up': bool(q.is_follow_up),
                    'timestamp': q.timestamp.isoformat() if q.timestamp else None
                })

            session.close()
            return questions_list

        except Exception as e:
            logger.error(f"Failed to get session questions: {e}")
            return []

    def list_sessions(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        List recent sessions

        Args:
            limit: Maximum number of sessions to return

        Returns:
            List of session dictionaries
        """
        try:
            session = self.Session()
            sessions = session.query(InterviewSession).order_by(
                InterviewSession.start_time.desc()
            ).limit(limit).all()

            sessions_list = []
            for s in sessions:
                sessions_list.append({
                    'session_id': s.session_id,
                    'start_time': s.start_time.isoformat() if s.start_time else None,
                    'status': s.status,
                    'duration_seconds': s.duration_seconds
                })

            session.close()
            return sessions_list

        except Exception as e:
            logger.error(f"Failed to list sessions: {e}")
            return []
