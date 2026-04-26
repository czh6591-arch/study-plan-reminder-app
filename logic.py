from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from database import DatabaseManager


class TaskManager:
    PRIORITY_CRITICAL = 3
    PRIORITY_HIGH = 2
    PRIORITY_NORMAL = 1
    
    def __init__(self, db_manager: DatabaseManager = None):
        self.db = db_manager or DatabaseManager()
    
    def get_task_status_info(self, task: Dict[str, Any]) -> Dict[str, Any]:
        today = datetime.now().date()
        deadline = datetime.strptime(task['deadline'], '%Y-%m-%d').date()
        
        is_overdue = not task['is_completed'] and deadline < today
        is_today = not task['is_completed'] and deadline == today
        is_soon = not task['is_completed'] and 0 < (deadline - today).days <= 3
        days_remaining = (deadline - today).days if not task['is_completed'] else None
        
        return {
            'is_overdue': is_overdue,
            'is_today': is_today,
            'is_soon': is_soon,
            'days_remaining': days_remaining,
            'is_high_priority': task.get('priority', 1) >= self.PRIORITY_HIGH
        }
    
    def sort_tasks(self, tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        def get_sort_key(task: Dict[str, Any]) -> tuple:
            status = self.get_task_status_info(task)
            
            if task['is_completed']:
                priority = 6
            elif status['is_overdue']:
                priority = 0
            elif status['is_today']:
                priority = 1
            elif status['is_high_priority']:
                priority = 2
            elif status['is_soon']:
                priority = 3
            else:
                priority = 4
            
            deadline = task['deadline']
            
            return (priority, deadline, task['created_at'])
        
        return sorted(tasks, key=get_sort_key)
    
    def check_can_complete(self, task_id: int) -> tuple:
        task = self.db.get_task(task_id)
        if not task:
            return False, "任务不存在"
        
        if task['is_completed']:
            return True, "任务已完成"
        
        prerequisites = self.db.get_prerequisites(task_id)
        incomplete_prereqs = []
        
        for prereq_id in prerequisites:
            prereq_task = self.db.get_task(prereq_id)
            if prereq_task and not prereq_task['is_completed']:
                incomplete_prereqs.append(prereq_task['content'][:30] + "...")
        
        if incomplete_prereqs:
            return False, f"存在未完成的前置任务: {', '.join(incomplete_prereqs)}"
        
        return True, "可以完成"
    
    def complete_task_with_check(self, task_id: int) -> tuple:
        can_complete, message = self.check_can_complete(task_id)
        if can_complete:
            self.db.complete_task(task_id)
            return True, "任务已标记为完成"
        return False, message
    
    def get_task_with_details(self, task_id: int) -> Optional[Dict[str, Any]]:
        task = self.db.get_task(task_id)
        if not task:
            return None
        
        status = self.get_task_status_info(task)
        total_study_hours = self.db.get_total_study_hours(task_id)
        prerequisites = self.db.get_prerequisites(task_id)
        dependents = self.db.get_dependent_tasks(task_id)
        
        task_with_details = task.copy()
        task_with_details.update({
            'status_info': status,
            'total_study_hours': total_study_hours,
            'prerequisite_ids': prerequisites,
            'dependent_ids': dependents
        })
        
        return task_with_details
    
    def get_all_tasks_with_details(self, include_deleted: bool = False) -> List[Dict[str, Any]]:
        tasks = self.db.get_all_tasks(include_deleted=include_deleted)
        tasks_with_details = []
        
        for task in tasks:
            task_with_details = self.get_task_with_details(task['id'])
            if task_with_details:
                tasks_with_details.append(task_with_details)
        
        return tasks_with_details
    
    def get_sorted_active_tasks(self) -> List[Dict[str, Any]]:
        tasks = self.get_all_tasks_with_details(include_deleted=False)
        return self.sort_tasks(tasks)
    
    def get_startup_reminder(self) -> Dict[str, Any]:
        overdue_count, today_count = self.db.get_overdue_and_today_tasks()
        
        active_tasks = self.db.get_active_tasks()
        uncompleted_tasks = [t for t in active_tasks if not t['is_completed']]
        
        return {
            'overdue_count': overdue_count,
            'today_count': today_count,
            'total_uncompleted': len(uncompleted_tasks)
        }


class StatisticsManager:
    def __init__(self, db_manager: DatabaseManager = None):
        self.db = db_manager or DatabaseManager()
        self.task_manager = TaskManager(self.db)
    
    def get_weekly_stats(self, week_offset: int = 0) -> Dict[str, Any]:
        today = datetime.now()
        week_start = today - timedelta(days=today.weekday() + week_offset * 7)
        return self.db.get_weekly_statistics(week_start)
    
    def get_subject_distribution(self) -> Dict[str, Any]:
        tasks = self.db.get_active_tasks()
        
        subject_stats = {}
        for task in tasks:
            subject = task['subject']
            if subject not in subject_stats:
                subject_stats[subject] = {
                    'total': 0,
                    'completed': 0,
                    'total_hours': 0,
                    'study_hours': 0
                }
            
            subject_stats[subject]['total'] += 1
            if task['is_completed']:
                subject_stats[subject]['completed'] += 1
            subject_stats[subject]['total_hours'] += task['estimated_hours']
            subject_stats[subject]['study_hours'] += self.db.get_total_study_hours(task['id'])
        
        return subject_stats
    
    def get_completion_rate(self) -> float:
        tasks = self.db.get_active_tasks()
        if not tasks:
            return 0.0
        
        completed = sum(1 for t in tasks if t['is_completed'])
        return completed / len(tasks)


class ImportExportManager:
    def __init__(self, db_manager: DatabaseManager = None):
        self.db = db_manager or DatabaseManager()
    
    def export_to_csv(self, filepath: str) -> tuple:
        import csv
        
        try:
            tasks = self.db.get_all_tasks(include_deleted=False)
            study_records = self.db.get_study_records()
            
            with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                
                writer.writerow(['=== TASKS ==='])
                if tasks:
                    headers = ['id', 'subject', 'content', 'deadline', 'estimated_hours',
                              'is_completed', 'priority', 'created_at', 'completed_at']
                    writer.writerow(headers)
                    
                    for task in tasks:
                        writer.writerow([
                            task['id'], task['subject'], task['content'],
                            task['deadline'], task['estimated_hours'],
                            task['is_completed'], task['priority'],
                            task['created_at'], task['completed_at']
                        ])
                
                writer.writerow([])
                writer.writerow(['=== STUDY_RECORDS ==='])
                if study_records:
                    headers = ['id', 'task_id', 'study_date', 'duration_hours', 'notes', 'created_at']
                    writer.writerow(headers)
                    
                    for record in study_records:
                        writer.writerow([
                            record['id'], record['task_id'], record['study_date'],
                            record['duration_hours'], record['notes'], record['created_at']
                        ])
            
            return True, f"成功导出 {len(tasks)} 个任务和 {len(study_records)} 条学习记录"
        except Exception as e:
            return False, f"导出失败: {str(e)}"
    
    def import_from_csv(self, filepath: str) -> tuple:
        import csv
        
        try:
            tasks_imported = 0
            records_imported = 0
            
            with open(filepath, 'r', encoding='utf-8-sig') as f:
                reader = csv.reader(f)
                rows = list(reader)
            
            current_section = None
            headers = None
            
            for row in rows:
                if not row:
                    continue
                
                if row[0] == '=== TASKS ===':
                    current_section = 'tasks'
                    headers = None
                    continue
                elif row[0] == '=== STUDY_RECORDS ===':
                    current_section = 'study_records'
                    headers = None
                    continue
                
                if current_section == 'tasks':
                    if headers is None:
                        headers = row
                        continue
                    
                    if len(row) >= len(headers):
                        try:
                            subject = row[headers.index('subject')] if 'subject' in headers else row[1]
                            content = row[headers.index('content')] if 'content' in headers else row[2]
                            deadline = row[headers.index('deadline')] if 'deadline' in headers else row[3]
                            estimated_hours = float(row[headers.index('estimated_hours')]) if 'estimated_hours' in headers else 0
                            priority = int(row[headers.index('priority')]) if 'priority' in headers else 1
                            
                            self.db.add_task(subject, content, deadline, estimated_hours, priority)
                            tasks_imported += 1
                        except (ValueError, IndexError):
                            continue
                
                elif current_section == 'study_records':
                    if headers is None:
                        headers = row
                        continue
                    
                    if len(row) >= len(headers):
                        try:
                            task_id = int(row[headers.index('task_id')]) if 'task_id' in headers else int(row[1])
                            study_date = row[headers.index('study_date')] if 'study_date' in headers else row[2]
                            duration_hours = float(row[headers.index('duration_hours')]) if 'duration_hours' in headers else 0
                            notes = row[headers.index('notes')] if 'notes' in headers and headers.index('notes') < len(row) else None
                            
                            self.db.add_study_record(task_id, study_date, duration_hours, notes)
                            records_imported += 1
                        except (ValueError, IndexError):
                            continue
            
            return True, f"成功导入 {tasks_imported} 个任务和 {records_imported} 条学习记录"
        except Exception as e:
            return False, f"导入失败: {str(e)}"
