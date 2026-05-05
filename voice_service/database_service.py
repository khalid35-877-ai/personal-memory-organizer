"""
PostgreSQL Database Service for Personal Memory Organizer
Provides advanced database features beyond SQLite
"""

import psycopg2
from psycopg2.extras import RealDictCursor
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from config import config

class PostgreSQLService:
    def __init__(self):
        self.connection_params = {
            'host': config.POSTGRES_HOST,
            'port': config.POSTGRES_PORT,
            'database': config.POSTGRES_DB,
            'user': config.POSTGRES_USER,
            'password': config.POSTGRES_PASSWORD
        }
        self.connection = None

    def connect(self):
        """Establish database connection"""
        try:
            self.connection = psycopg2.connect(**self.connection_params)
            self.connection.autocommit = False
            print("Connected to PostgreSQL database")
            return True
        except Exception as e:
            print(f"Failed to connect to PostgreSQL: {e}")
            return False

    def disconnect(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            self.connection = None

    def create_tables(self):
        """Create necessary tables"""
        if not self.connection:
            return False

        try:
            with self.connection.cursor() as cursor:
                # Memories table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS memories (
                        id SERIAL PRIMARY KEY,
                        title VARCHAR(255) NOT NULL,
                        content TEXT,
                        source VARCHAR(50) DEFAULT 'manual',
                        is_important BOOLEAN DEFAULT FALSE,
                        has_reminder BOOLEAN DEFAULT FALSE,
                        reminder_time TIMESTAMP,
                        tags TEXT[],  -- PostgreSQL array type
                        attachments TEXT[],  -- PostgreSQL array type
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)

                # Full-text search index
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_memories_content_fts
                    ON memories USING gin(to_tsvector('english', title || ' ' || content))
                """)

                # Tags index
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_memories_tags
                    ON memories USING gin(tags)
                """)

                # AI insights table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS memory_insights (
                        id SERIAL PRIMARY KEY,
                        memory_id INTEGER REFERENCES memories(id) ON DELETE CASCADE,
                        insight_type VARCHAR(50),
                        content TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)

                self.connection.commit()
                print("Database tables created successfully")
                return True

        except Exception as e:
            print(f"Error creating tables: {e}")
            self.connection.rollback()
            return False

    def insert_memory(self, memory_data: Dict[str, Any]) -> Optional[int]:
        """Insert a new memory"""
        if not self.connection:
            return None

        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO memories (title, content, source, is_important, has_reminder,
                                       reminder_time, tags, attachments)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                """, (
                    memory_data['title'],
                    memory_data['content'],
                    memory_data.get('source', 'manual'),
                    memory_data.get('is_important', False),
                    memory_data.get('has_reminder', False),
                    memory_data.get('reminder_time'),
                    memory_data.get('tags', []),
                    memory_data.get('attachments', [])
                ))

                memory_id = cursor.fetchone()[0]
                self.connection.commit()
                return memory_id

        except Exception as e:
            print(f"Error inserting memory: {e}")
            self.connection.rollback()
            return None

    def get_memories(self, limit: int = 50, offset: int = 0,
                    search_query: str = None, tags: List[str] = None) -> List[Dict]:
        """Get memories with optional filtering"""
        if not self.connection:
            return []

        try:
            with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
                query = """
                    SELECT id, title, content, source, is_important, has_reminder,
                           reminder_time, tags, attachments, created_at, updated_at
                    FROM memories
                """

                conditions = []
                params = []

                if search_query:
                    conditions.append("to_tsvector('english', title || ' ' || content) @@ plainto_tsquery('english', %s)")
                    params.append(search_query)

                if tags:
                    conditions.append("tags && %s")
                    params.append(tags)

                if conditions:
                    query += " WHERE " + " AND ".join(conditions)

                query += " ORDER BY created_at DESC LIMIT %s OFFSET %s"
                params.extend([limit, offset])

                cursor.execute(query, params)
                results = cursor.fetchall()

                # Convert to list of dicts
                memories = []
                for row in results:
                    memory = dict(row)
                    # Convert datetime objects to ISO strings
                    if memory['created_at']:
                        memory['created_at'] = memory['created_at'].isoformat()
                    if memory['updated_at']:
                        memory['updated_at'] = memory['updated_at'].isoformat()
                    if memory['reminder_time']:
                        memory['reminder_time'] = memory['reminder_time'].isoformat()
                    memories.append(memory)

                return memories

        except Exception as e:
            print(f"Error getting memories: {e}")
            return []

    def update_memory(self, memory_id: int, updates: Dict[str, Any]) -> bool:
        """Update a memory"""
        if not self.connection:
            return False

        try:
            with self.connection.cursor() as cursor:
                # Build dynamic update query
                set_parts = []
                params = []

                for key, value in updates.items():
                    if key in ['title', 'content', 'source', 'is_important', 'has_reminder', 'reminder_time', 'tags', 'attachments']:
                        set_parts.append(f"{key} = %s")
                        params.append(value)

                if not set_parts:
                    return False

                set_parts.append("updated_at = CURRENT_TIMESTAMP")

                query = f"UPDATE memories SET {', '.join(set_parts)} WHERE id = %s"
                params.append(memory_id)

                cursor.execute(query, params)
                self.connection.commit()

                return cursor.rowcount > 0

        except Exception as e:
            print(f"Error updating memory: {e}")
            self.connection.rollback()
            return False

    def delete_memory(self, memory_id: int) -> bool:
        """Delete a memory"""
        if not self.connection:
            return False

        try:
            with self.connection.cursor() as cursor:
                cursor.execute("DELETE FROM memories WHERE id = %s", (memory_id,))
                self.connection.commit()
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error deleting memory: {e}")
            self.connection.rollback()
            return False

    def add_memory_insight(self, memory_id: int, insight_type: str, content: str) -> Optional[int]:
        """Add an AI-generated insight for a memory"""
        if not self.connection:
            return None

        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO memory_insights (memory_id, insight_type, content)
                    VALUES (%s, %s, %s)
                    RETURNING id
                """, (memory_id, insight_type, content))

                insight_id = cursor.fetchone()[0]
                self.connection.commit()
                return insight_id

        except Exception as e:
            print(f"Error adding insight: {e}")
            self.connection.rollback()
            return None

    def get_memory_insights(self, memory_id: int) -> List[Dict]:
        """Get AI insights for a memory"""
        if not self.connection:
            return []

        try:
            with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT id, insight_type, content, created_at
                    FROM memory_insights
                    WHERE memory_id = %s
                    ORDER BY created_at DESC
                """, (memory_id,))

                results = cursor.fetchall()
                insights = []
                for row in results:
                    insight = dict(row)
                    if insight['created_at']:
                        insight['created_at'] = insight['created_at'].isoformat()
                    insights.append(insight)

                return insights

        except Exception as e:
            print(f"Error getting insights: {e}")
            return []

# Global database service instance
db_service = PostgreSQLService()