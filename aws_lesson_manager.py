import boto3
import json
from datetime import datetime, timedelta
from typing import List, Dict
import uuid
import logging

logger = logging.getLogger(__name__)

class AWSLessonManager:
    def __init__(self):
        self.dynamodb = boto3.resource('dynamodb')
        self.table_name = 'data-engineer-lessons'
        self.table = None
        
    async def _ensure_table(self):
        if self.table is None:
            try:
                self.table = self.dynamodb.Table(self.table_name)
                self.table.load()
            except Exception as e:
                logger.error(f"Table not found: {e}")
                # Table will be created via CloudFormation
                raise
    
    async def save_lesson(self, content: str):
        await self._ensure_table()
        
        topic_tags = self._extract_topic_tags(content)
        
        item = {
            'lesson_id': str(uuid.uuid4()),
            'content': content,
            'topic_tags': topic_tags,
            'sent_at': datetime.now().isoformat(),
            'ttl': int((datetime.now() + timedelta(days=365)).timestamp())  # Auto-delete after 1 year
        }
        
        try:
            self.table.put_item(Item=item)
            logger.info(f"Lesson saved to DynamoDB: {item['lesson_id']}")
        except Exception as e:
            logger.error(f"Failed to save lesson: {e}")
            raise
    
    async def get_recent_topics(self, days: int = 7) -> List[str]:
        await self._ensure_table()
        
        cutoff_date = datetime.now() - timedelta(days=days)
        
        try:
            response = self.table.scan(
                FilterExpression="sent_at > :cutoff",
                ExpressionAttributeValues={
                    ':cutoff': cutoff_date.isoformat()
                },
                ProjectionExpression="topic_tags"
            )
            
            recent_topics = []
            for item in response['Items']:
                if item.get('topic_tags'):
                    recent_topics.extend(item['topic_tags'])
            
            return list(set(recent_topics))
            
        except Exception as e:
            logger.error(f"Failed to get recent topics: {e}")
            return []
    
    async def get_recent_lessons_content(self, days: int = 14) -> List[str]:
        await self._ensure_table()
        
        cutoff_date = datetime.now() - timedelta(days=days)
        
        try:
            response = self.table.scan(
                FilterExpression="sent_at > :cutoff",
                ExpressionAttributeValues={
                    ':cutoff': cutoff_date.isoformat()
                },
                ProjectionExpression="content, sent_at",
                Limit=10
            )
            
            # Sort by sent_at (most recent first)
            items = sorted(response['Items'], 
                          key=lambda x: x['sent_at'], reverse=True)
            
            return [item['content'] for item in items]
            
        except Exception as e:
            logger.error(f"Failed to get recent content: {e}")
            return []
    
    async def is_lesson_too_similar(self, new_lesson: str, similarity_threshold: float = 0.7) -> bool:
        recent_lessons = await self.get_recent_lessons_content(7)
        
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
    
    async def get_lesson_context(self) -> Dict:
        await self._ensure_table()
        
        try:
            response = self.table.describe_table()
            total_lessons = response['Table']['ItemCount']
            
            recent_topics = await self.get_recent_topics()
            
            return {
                'total_lessons_sent': total_lessons,
                'recent_topics': recent_topics,
                'experience_level': 'progressive'
            }
            
        except Exception as e:
            logger.error(f"Failed to get lesson context: {e}")
            return {
                'total_lessons_sent': 0,
                'recent_topics': [],
                'experience_level': 'beginner'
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