import sqlite3
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple, Any


class DatabaseManager:
    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = os.path.join(os.path.dirname(__file__), 'study_plan.db')
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                color TEXT DEFAULT '#4CAF50'
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject TEXT NOT NULL,
                content TEXT NOT NULL,
                deadline TEXT NOT NULL,
                estimated_hours REAL DEFAULT 0,
                is_completed INTEGER DEFAULT 0,
                priority INTEGER DEFAULT 1,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                completed_at TEXT,
                is_deleted INTEGER DEFAULT 0,
                deleted_at TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS task_dependencies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                prerequisite_task_id INTEGER NOT NULL,
                FOREIGN KEY (task_id) REFERENCES tasks (id),
                FOREIGN KEY (prerequisite_task_id) REFERENCES tasks (id),
                UNIQUE (task_id, prerequisite_task_id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS study_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                study_date TEXT NOT NULL,
                duration_hours REAL NOT NULL,
                notes TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES tasks (id)
            )
        ''')
        
        cursor.execute('SELECT COUNT(*) FROM subjects')
        if cursor.fetchone()[0] == 0:
            default_subjects = [
                ('数学', '#2196F3'),
                ('英语', '#9C27B0'),
                ('物理', '#FF9800'),
                ('化学', '#4CAF50'),
                ('编程', '#607D8B'),
            ]
            cursor.executemany(
                'INSERT INTO subjects (name, color) VALUES (?, ?)',
                default_subjects
            )
        
        conn.commit()
        conn.close()
    
    def add_task(self, subject: str, content: str, deadline: str, 
                 estimated_hours: float = 0, priority: int = 1,
                 prerequisite_ids: List[int] = None) -> int:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO tasks (subject, content, deadline, estimated_hours, priority)
            VALUES (?, ?, ?, ?, ?)
        ''', (subject, content, deadline, estimated_hours, priority))
        
        task_id = cursor.lastrowid
        
        if prerequisite_ids:
            for prereq_id in prerequisite_ids:
                try:
                    cursor.execute('''
                        INSERT INTO task_dependencies (task_id, prerequisite_task_id)
                        VALUES (?, ?)
                    ''', (task_id, prereq_id))
                except sqlite3.IntegrityError:
                    pass
        
        conn.commit()
        conn.close()
        return task_id
    
    def update_task(self, task_id: int, subject: str = None, content: str = None,
                    deadline: str = None, estimated_hours: float = None,
                    priority: int = None, prerequisite_ids: List[int] = None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        updates = []
        values = []
        
        if subject is not None:
            updates.append('subject = ?')
            values.append(subject)
        if content is not None:
            updates.append('content = ?')
            values.append(content)
        if deadline is not None:
            updates.append('deadline = ?')
            values.append(deadline)
        if estimated_hours is not None:
            updates.append('estimated_hours = ?')
            values.append(estimated_hours)
        if priority is not None:
            updates.append('priority = ?')
            values.append(priority)
        
        if updates:
            values.append(task_id)
            cursor.execute(
                f'UPDATE tasks SET {", ".join(updates)} WHERE id = ?',
                values
            )
        
        if prerequisite_ids is not None:
            cursor.execute('DELETE FROM task_dependencies WHERE task_id = ?', (task_id,))
            for prereq_id in prerequisite_ids:
                try:
                    cursor.execute('''
                        INSERT INTO task_dependencies (task_id, prerequisite_task_id)
                        VALUES (?, ?)
                    ''', (task_id, prereq_id))
                except sqlite3.IntegrityError:
                    pass
        
        conn.commit()
        conn.close()
    
    def delete_task(self, task_id: int, permanent: bool = False):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if permanent:
            cursor.execute('DELETE FROM task_dependencies WHERE task_id = ? OR prerequisite_task_id = ?', 
                          (task_id, task_id))
            cursor.execute('DELETE FROM study_records WHERE task_id = ?', (task_id,))
            cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
        else:
            cursor.execute('''
                UPDATE tasks 
                SET is_deleted = 1, deleted_at = CURRENT_TIMESTAMP 
                WHERE id = ?
            ''', (task_id,))
        
        conn.commit()
        conn.close()
    
    def restore_task(self, task_id: int):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE tasks 
            SET is_deleted = 0, deleted_at = NULL 
            WHERE id = ?
        ''', (task_id,))
        
        conn.commit()
        conn.close()
    
    def complete_task(self, task_id: int):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE tasks 
            SET is_completed = 1, completed_at = CURRENT_TIMESTAMP 
            WHERE id = ?
        ''', (task_id,))
        
        conn.commit()
        conn.close()
    
    def uncomplete_task(self, task_id: int):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE tasks 
            SET is_completed = 0, completed_at = NULL 
            WHERE id = ?
        ''', (task_id,))
        
        conn.commit()
        conn.close()
    
    def get_task(self, task_id: int) -> Optional[Dict[str, Any]]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None
    
    def get_all_tasks(self, include_deleted: bool = False) -> List[Dict[str, Any]]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if include_deleted:
            cursor.execute('SELECT * FROM tasks ORDER BY created_at DESC')
        else:
            cursor.execute('SELECT * FROM tasks WHERE is_deleted = 0 ORDER BY created_at DESC')
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_active_tasks(self) -> List[Dict[str, Any]]:
        return self.get_all_tasks(include_deleted=False)
    
    def get_deleted_tasks(self) -> List[Dict[str, Any]]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM tasks WHERE is_deleted = 1 ORDER BY deleted_at DESC')
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_prerequisites(self, task_id: int) -> List[int]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT prerequisite_task_id FROM task_dependencies 
            WHERE task_id = ?
        ''', (task_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [row['prerequisite_task_id'] for row in rows]
    
    def get_dependent_tasks(self, task_id: int) -> List[int]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT task_id FROM task_dependencies 
            WHERE prerequisite_task_id = ?
        ''', (task_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [row['task_id'] for row in rows]
    
    def add_study_record(self, task_id: int, study_date: str, 
                         duration_hours: float, notes: str = None) -> int:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO study_records (task_id, study_date, duration_hours, notes)
            VALUES (?, ?, ?, ?)
        ''', (task_id, study_date, duration_hours, notes))
        
        record_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return record_id
    
    def get_study_records(self, task_id: int = None) -> List[Dict[str, Any]]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if task_id:
            cursor.execute('''
                SELECT * FROM study_records 
                WHERE task_id = ? 
                ORDER BY study_date DESC, created_at DESC
            ''', (task_id,))
        else:
            cursor.execute('SELECT * FROM study_records ORDER BY study_date DESC, created_at DESC')
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_total_study_hours(self, task_id: int) -> float:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT SUM(duration_hours) FROM study_records WHERE task_id = ?
        ''', (task_id,))
        
        result = cursor.fetchone()[0]
        conn.close()
        
        return result or 0.0
    
    def get_weekly_statistics(self, week_start: datetime = None) -> Dict[str, Any]:
        if week_start is None:
            today = datetime.now()
            week_start = today - timedelta(days=today.weekday())
        
        week_end = week_start + timedelta(days=6)
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COUNT(*) as completed_count,
                   COALESCE(SUM(estimated_hours), 0) as total_estimated_hours
            FROM tasks 
            WHERE is_completed = 1
            AND is_deleted = 0
            AND date(completed_at) >= date(?)
            AND date(completed_at) <= date(?)
        ''', (week_start.strftime('%Y-%m-%d'), week_end.strftime('%Y-%m-%d')))
        
        task_stats = cursor.fetchone()
        
        cursor.execute('''
            SELECT t.subject,
                   COUNT(DISTINCT t.id) as task_count,
                   COALESCE(SUM(sr.duration_hours), 0) as study_hours
            FROM tasks t
            LEFT JOIN study_records sr ON t.id = sr.task_id
            WHERE t.is_deleted = 0
            AND (sr.study_date >= date(?) OR sr.study_date IS NULL)
            AND (sr.study_date <= date(?) OR sr.study_date IS NULL)
            GROUP BY t.subject
        ''', (week_start.strftime('%Y-%m-%d'), week_end.strftime('%Y-%m-%d')))
        
        subject_stats = cursor.fetchall()
        
        cursor.execute('''
            SELECT COALESCE(SUM(duration_hours), 0) as total_study_hours
            FROM study_records
            WHERE date(study_date) >= date(?)
            AND date(study_date) <= date(?)
        ''', (week_start.strftime('%Y-%m-%d'), week_end.strftime('%Y-%m-%d')))
        
        total_study = cursor.fetchone()
        
        conn.close()
        
        return {
            'week_start': week_start.strftime('%Y-%m-%d'),
            'week_end': week_end.strftime('%Y-%m-%d'),
            'completed_tasks': task_stats['completed_count'] or 0,
            'total_estimated_hours': task_stats['total_estimated_hours'] or 0,
            'total_study_hours': total_study['total_study_hours'] or 0,
            'subjects': [dict(row) for row in subject_stats]
        }
    
    def get_overdue_and_today_tasks(self) -> Tuple[int, int]:
        today = datetime.now().strftime('%Y-%m-%d')
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COUNT(*) FROM tasks 
            WHERE is_completed = 0 
            AND is_deleted = 0
            AND deadline < ?
        ''', (today,))
        overdue_count = cursor.fetchone()[0]
        
        cursor.execute('''
            SELECT COUNT(*) FROM tasks 
            WHERE is_completed = 0 
            AND is_deleted = 0
            AND deadline = ?
        ''', (today,))
        today_count = cursor.fetchone()[0]
        
        conn.close()
        
        return overdue_count, today_count
    
    def get_subjects(self) -> List[Dict[str, Any]]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM subjects ORDER BY name')
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def add_subject(self, name: str, color: str = '#4CAF50') -> int:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('INSERT INTO subjects (name, color) VALUES (?, ?)', (name, color))
            subject_id = cursor.lastrowid
            conn.commit()
        except sqlite3.IntegrityError:
            subject_id = None
        finally:
            conn.close()
        
        return subject_id
