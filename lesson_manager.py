import sqlite3
import json
from datetime import datetime, timedelta
from typing import List, Dict

class LessonManager:
    def __init__(self, db_path='lessons.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS lessons (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    topic_tags TEXT,
                    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    user_engagement TEXT
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_progress (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    skill_level TEXT DEFAULT 'beginner',
                    preferred_topics TEXT,
                    last_active TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()
    
    def save_lesson(self, content: str):
        topic_tags = self._extract_topic_tags(content)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO lessons (content, topic_tags) 
                VALUES (?, ?)
            ''', (content, json.dumps(topic_tags)))
            conn.commit()
    
    def get_recent_topics(self, days: int = 7) -> List[str]:
        cutoff_date = datetime.now() - timedelta(days=days)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT topic_tags FROM lessons 
                WHERE sent_at > ? 
                ORDER BY sent_at DESC
            ''', (cutoff_date,))
            
            recent_topics = []
            for row in cursor.fetchall():
                if row[0]:
                    topics = json.loads(row[0])
                    recent_topics.extend(topics)
            
            return list(set(recent_topics))
    
    def get_recent_lessons_content(self, days: int = 14) -> List[str]:
        cutoff_date = datetime.now() - timedelta(days=days)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT content FROM lessons 
                WHERE sent_at > ? 
                ORDER BY sent_at DESC 
                LIMIT 10
            ''', (cutoff_date,))
            
            return [row[0] for row in cursor.fetchall()]
    
    def is_lesson_too_similar(self, new_lesson: str, similarity_threshold: float = 0.7) -> bool:
        recent_lessons = self.get_recent_lessons_content(7)
        
        if not recent_lessons:
            return False
        
        new_lesson_words = set(new_lesson.lower().split())
        
        for recent_lesson in recent_lessons:
            recent_words = set(recent_lesson.lower().split())
            
            if len(new_lesson_words) == 0 or len(recent_words) == 0:
                continue
                
            intersection = len(new_lesson_words.intersection(recent_words))
            union = len(new_lesson_words.union(recent_words))
            
            if union > 0:
                similarity = intersection / union
                if similarity > similarity_threshold:
                    return True
        
        return False
    
    def get_lesson_context(self) -> Dict:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('SELECT COUNT(*) FROM lessons')
            total_lessons = cursor.fetchone()[0]
            
            recent_topics = self.get_recent_topics()
            
            return {
                'total_lessons_sent': total_lessons,
                'recent_topics': recent_topics,
                'experience_level': 'progressive'
            }
    
    def _extract_topic_tags(self, content: str) -> List[str]:
        data_engineering_keywords = {
            'pipeline': 'data-pipelines',
            'etl': 'etl',
            'kafka': 'streaming',
            'airflow': 'orchestration',
            'spark': 'processing',
            'warehouse': 'data-warehousing',
            'lake': 'data-lakes',
            'quality': 'data-quality',
            'monitoring': 'monitoring',
            'aws': 'cloud-aws',
            'gcp': 'cloud-gcp',
            'azure': 'cloud-azure',
            'sql': 'sql',
            'nosql': 'nosql',
            'streaming': 'streaming',
            'batch': 'batch-processing'
        }
        
        content_lower = content.lower()
        found_tags = []
        
        for keyword, tag in data_engineering_keywords.items():
            if keyword in content_lower:
                found_tags.append(tag)
        
        return found_tags[:3]