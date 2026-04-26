import sys
import os

def setup_qt_plugins():
    for path in sys.path:
        possible_paths = [
            os.path.join(path, 'PyQt5', 'Qt5', 'plugins'),
            os.path.join(path, 'PyQt5', 'Qt', 'plugins'),
            os.path.join(path, 'PyQt5', 'plugins'),
        ]
        
        for plugin_path in possible_paths:
            platforms_path = os.path.join(plugin_path, 'platforms')
            if os.path.exists(platforms_path):
                os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = plugin_path
                return True
    
    return False

setup_qt_plugins()

from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QTextEdit, QDateEdit, QSpinBox,
    QDoubleSpinBox, QComboBox, QListWidget, QListWidgetItem, QTableWidget,
    QTableWidgetItem, QGroupBox, QTabWidget, QSplitter, QMessageBox,
    QFileDialog, QDialog, QCheckBox, QDialogButtonBox, QMenu, QMenuBar,
    QToolBar, QAction, QStatusBar, QHeaderView, QFrame, QScrollArea,
    QGridLayout, QProgressBar
)
from PyQt5.QtCore import Qt, QDate, QSize, pyqtSignal
from PyQt5.QtGui import QFont, QColor, QBrush

from database import DatabaseManager
from logic import TaskManager, StatisticsManager, ImportExportManager
from styles import get_stylesheet

import matplotlib
matplotlib.use('Qt5Agg')

from matplotlib import font_manager
import matplotlib.pyplot as plt

def setup_matplotlib_chinese():
    font_names = [
        'Microsoft YaHei',
        'SimHei',
        'SimSun',
        'NSimSun',
        'FangSong',
        'KaiTi',
        'MingLiU',
        'PMingLiU',
        'Arial Unicode MS',
    ]
    
    font_path = None
    for name in font_names:
        try:
            font_prop = font_manager.FontProperties(family=name)
            if font_prop.get_name():
                font_path = font_manager.findfont(font_prop)
                break
        except:
            continue
    
    if font_path:
        plt.rcParams['font.family'] = font_prop.get_name()
        plt.rcParams['font.sans-serif'] = [font_prop.get_name()] + plt.rcParams['font.sans-serif']
        plt.rcParams['axes.unicode_minus'] = False

setup_matplotlib_chinese()

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class TaskDialog(QDialog):
    def __init__(self, parent=None, task_id: int = None, db_manager: DatabaseManager = None):
        super().__init__(parent)
        self.db = db_manager or DatabaseManager()
        self.task_id = task_id
        self.task_manager = TaskManager(self.db)
        self.prerequisite_ids = []
        self.init_ui()
        
        if task_id:
            self.load_task()
    
    def init_ui(self):
        self.setWindowTitle("添加任务" if not self.task_id else "编辑任务")
        self.setMinimumSize(500, 600)
        self.setStyleSheet(get_stylesheet())
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        header_label = QLabel("📝 任务详情")
        header_label.setProperty("class", "header")
        layout.addWidget(header_label)
        
        form_group = QGroupBox("基本信息")
        form_layout = QGridLayout(form_group)
        form_layout.setSpacing(10)
        
        row = 0
        
        subject_label = QLabel("科目:")
        form_layout.addWidget(subject_label, row, 0)
        
        self.subject_combo = QComboBox()
        self.subject_combo.setEditable(True)
        self.load_subjects()
        form_layout.addWidget(self.subject_combo, row, 1)
        row += 1
        
        content_label = QLabel("任务内容:")
        form_layout.addWidget(content_label, row, 0)
        
        self.content_edit = QTextEdit()
        self.content_edit.setPlaceholderText("请输入任务详情...")
        self.content_edit.setMaximumHeight(100)
        form_layout.addWidget(self.content_edit, row, 1)
        row += 1
        
        deadline_label = QLabel("截止日期:")
        form_layout.addWidget(deadline_label, row, 0)
        
        self.deadline_edit = QDateEdit()
        self.deadline_edit.setCalendarPopup(True)
        self.deadline_edit.setDate(QDate.currentDate().addDays(1))
        self.deadline_edit.setDisplayFormat("yyyy-MM-dd")
        form_layout.addWidget(self.deadline_edit, row, 1)
        row += 1
        
        hours_label = QLabel("预计耗时(小时):")
        form_layout.addWidget(hours_label, row, 0)
        
        self.hours_spin = QDoubleSpinBox()
        self.hours_spin.setRange(0, 1000)
        self.hours_spin.setSingleStep(0.5)
        self.hours_spin.setValue(1)
        form_layout.addWidget(self.hours_spin, row, 1)
        row += 1
        
        priority_label = QLabel("优先级:")
        form_layout.addWidget(priority_label, row, 0)
        
        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["普通", "高", "紧急"])
        form_layout.addWidget(self.priority_combo, row, 1)
        row += 1
        
        layout.addWidget(form_group)
        
        prereq_group = QGroupBox("前置任务（可选）")
        prereq_layout = QVBoxLayout(prereq_group)
        
        prereq_info = QLabel("选择必须先完成的前置任务（按住Ctrl可多选）:")
        prereq_info.setProperty("class", "subtitle")
        prereq_layout.addWidget(prereq_info)
        
        self.prereq_list = QListWidget()
        self.prereq_list.setSelectionMode(QListWidget.MultiSelection)
        self.load_prereq_candidates()
        prereq_layout.addWidget(self.prereq_list)
        
        layout.addWidget(prereq_group)
        
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        cancel_btn = QPushButton("取消")
        cancel_btn.setProperty("class", "secondary")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("保存")
        save_btn.clicked.connect(self.save_task)
        button_layout.addWidget(save_btn)
        
        layout.addLayout(button_layout)
    
    def load_subjects(self):
        subjects = self.db.get_subjects()
        self.subject_combo.clear()
        for subject in subjects:
            self.subject_combo.addItem(subject['name'])
    
    def load_prereq_candidates(self):
        self.prereq_list.clear()
        tasks = self.db.get_active_tasks()
        
        for task in tasks:
            if self.task_id and task['id'] == self.task_id:
                continue
            if task['is_completed']:
                continue
            
            item_text = f"[{task['subject']}] {task['content'][:40]}"
            if len(task['content']) > 40:
                item_text += "..."
            
            item = QListWidgetItem(item_text)
            item.setData(Qt.UserRole, task['id'])
            self.prereq_list.addItem(item)
    
    def load_task(self):
        task = self.db.get_task(self.task_id)
        if not task:
            return
        
        self.subject_combo.setCurrentText(task['subject'])
        self.content_edit.setPlainText(task['content'])
        
        deadline = QDate.fromString(task['deadline'], "yyyy-MM-dd")
        self.deadline_edit.setDate(deadline)
        
        self.hours_spin.setValue(task['estimated_hours'])
        
        priority = task.get('priority', 1) - 1
        if 0 <= priority < self.priority_combo.count():
            self.priority_combo.setCurrentIndex(priority)
        
        prerequisites = self.db.get_prerequisites(self.task_id)
        self.prerequisite_ids = prerequisites
        
        for i in range(self.prereq_list.count()):
            item = self.prereq_list.item(i)
            if item.data(Qt.UserRole) in prerequisites:
                item.setSelected(True)
    
    def save_task(self):
        subject = self.subject_combo.currentText().strip()
        content = self.content_edit.toPlainText().strip()
        deadline = self.deadline_edit.date().toString("yyyy-MM-dd")
        estimated_hours = self.hours_spin.value()
        priority = self.priority_combo.currentIndex() + 1
        
        if not subject:
            QMessageBox.warning(self, "警告", "请输入科目名称")
            return
        if not content:
            QMessageBox.warning(self, "警告", "请输入任务内容")
            return
        
        selected_prereqs = []
        for item in self.prereq_list.selectedItems():
            selected_prereqs.append(item.data(Qt.UserRole))
        
        if self.task_id:
            self.db.update_task(
                self.task_id,
                subject=subject,
                content=content,
                deadline=deadline,
                estimated_hours=estimated_hours,
                priority=priority,
                prerequisite_ids=selected_prereqs
            )
        else:
            self.db.add_task(
                subject=subject,
                content=content,
                deadline=deadline,
                estimated_hours=estimated_hours,
                priority=priority,
                prerequisite_ids=selected_prereqs
            )
        
        self.accept()


class StudyRecordDialog(QDialog):
    def __init__(self, parent=None, task_id: int = None, db_manager: DatabaseManager = None):
        super().__init__(parent)
        self.db = db_manager or DatabaseManager()
        self.task_id = task_id
        self.init_ui()
        self.load_records()
    
    def init_ui(self):
        self.setWindowTitle("学习记录")
        self.setMinimumSize(600, 500)
        self.setStyleSheet(get_stylesheet())
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        header_label = QLabel("📚 学习记录管理")
        header_label.setProperty("class", "header")
        layout.addWidget(header_label)
        
        add_group = QGroupBox("添加新记录")
        add_layout = QGridLayout(add_group)
        add_layout.setSpacing(10)
        
        date_label = QLabel("学习日期:")
        add_layout.addWidget(date_label, 0, 0)
        
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setDisplayFormat("yyyy-MM-dd")
        add_layout.addWidget(self.date_edit, 0, 1)
        
        hours_label = QLabel("学习时长(小时):")
        add_layout.addWidget(hours_label, 0, 2)
        
        self.hours_spin = QDoubleSpinBox()
        self.hours_spin.setRange(0.1, 24)
        self.hours_spin.setSingleStep(0.5)
        self.hours_spin.setValue(1)
        add_layout.addWidget(self.hours_spin, 0, 3)
        
        notes_label = QLabel("备注:")
        add_layout.addWidget(notes_label, 1, 0)
        
        self.notes_edit = QLineEdit()
        self.notes_edit.setPlaceholderText("可选，记录学习内容...")
        add_layout.addWidget(self.notes_edit, 1, 1, 1, 2)
        
        add_btn = QPushButton("添加记录")
        add_btn.clicked.connect(self.add_record)
        add_layout.addWidget(add_btn, 1, 3)
        
        layout.addWidget(add_group)
        
        records_group = QGroupBox("历史记录")
        records_layout = QVBoxLayout(records_group)
        
        self.records_table = QTableWidget()
        self.records_table.setColumnCount(4)
        self.records_table.setHorizontalHeaderLabels(["日期", "时长(小时)", "备注", "操作"])
        self.records_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.records_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.records_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.records_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        records_layout.addWidget(self.records_table)
        
        layout.addWidget(records_group)
        
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        close_btn = QPushButton("关闭")
        close_btn.setProperty("class", "secondary")
        close_btn.clicked.connect(self.accept)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
    
    def load_records(self):
        if not self.task_id:
            return
        
        records = self.db.get_study_records(self.task_id)
        self.records_table.setRowCount(len(records))
        
        for row, record in enumerate(records):
            date_item = QTableWidgetItem(record['study_date'])
            self.records_table.setItem(row, 0, date_item)
            
            hours_item = QTableWidgetItem(f"{record['duration_hours']:.1f}")
            hours_item.setTextAlignment(Qt.AlignCenter)
            self.records_table.setItem(row, 1, hours_item)
            
            notes_item = QTableWidgetItem(record['notes'] or "")
            self.records_table.setItem(row, 2, notes_item)
            
            delete_btn = QPushButton("删除")
            delete_btn.setProperty("class", "danger")
            delete_btn.setMinimumWidth(60)
            delete_btn.clicked.connect(lambda checked, r=record['id']: self.delete_record(r))
            self.records_table.setCellWidget(row, 3, delete_btn)
    
    def add_record(self):
        if not self.task_id:
            return
        
        study_date = self.date_edit.date().toString("yyyy-MM-dd")
        duration_hours = self.hours_spin.value()
        notes = self.notes_edit.text().strip() or None
        
        self.db.add_study_record(self.task_id, study_date, duration_hours, notes)
        self.load_records()
        
        self.notes_edit.clear()
    
    def delete_record(self, record_id):
        reply = QMessageBox.question(
            self, "确认删除",
            "确定要删除这条学习记录吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('DELETE FROM study_records WHERE id = ?', (record_id,))
            conn.commit()
            conn.close()
            self.load_records()


class StatisticsWidget(QWidget):
    def __init__(self, parent=None, db_manager: DatabaseManager = None):
        super().__init__(parent)
        self.db = db_manager or DatabaseManager()
        self.stats_manager = StatisticsManager(self.db)
        self.week_offset = 0
        self.init_ui()
        self.refresh_data()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        header_layout = QHBoxLayout()
        
        header_label = QLabel("📊 学习统计")
        header_label.setProperty("class", "header")
        header_layout.addWidget(header_label)
        
        header_layout.addStretch()
        
        prev_week_btn = QPushButton("上一周")
        prev_week_btn.setProperty("class", "secondary")
        prev_week_btn.clicked.connect(self.previous_week)
        header_layout.addWidget(prev_week_btn)
        
        self.week_label = QLabel("本周")
        self.week_label.setProperty("class", "subtitle")
        header_layout.addWidget(self.week_label)
        
        next_week_btn = QPushButton("下一周")
        next_week_btn.setProperty("class", "secondary")
        next_week_btn.clicked.connect(self.next_week)
        header_layout.addWidget(next_week_btn)
        
        refresh_btn = QPushButton("刷新")
        refresh_btn.clicked.connect(self.refresh_data)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        stats_group = QGroupBox("本周概况")
        stats_layout = QHBoxLayout(stats_group)
        
        self.completed_label = QLabel("完成任务: 0")
        self.completed_label.setProperty("class", "header")
        stats_layout.addWidget(self.completed_label)
        
        self.study_hours_label = QLabel("学习时长: 0小时")
        self.study_hours_label.setProperty("class", "header")
        stats_layout.addWidget(self.study_hours_label)
        
        layout.addWidget(stats_group)
        
        splitter = QSplitter(Qt.Vertical)
        
        chart_group = QGroupBox("科目学习分布")
        chart_layout = QVBoxLayout(chart_group)
        
        self.figure = Figure(figsize=(8, 4), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        chart_layout.addWidget(self.canvas)
        
        splitter.addWidget(chart_group)
        
        detail_group = QGroupBox("详细统计")
        detail_layout = QVBoxLayout(detail_group)
        
        self.stats_table = QTableWidget()
        self.stats_table.setColumnCount(4)
        self.stats_table.setHorizontalHeaderLabels(["科目", "任务数", "学习时长(小时)", "占比"])
        self.stats_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        detail_layout.addWidget(self.stats_table)
        
        splitter.addWidget(detail_group)
        
        splitter.setSizes([300, 200])
        layout.addWidget(splitter)
    
    def refresh_data(self):
        stats = self.stats_manager.get_weekly_stats(self.week_offset)
        
        if self.week_offset == 0:
            week_text = "本周"
        elif self.week_offset == -1:
            week_text = "上周"
        else:
            week_text = f"{abs(self.week_offset)}周前"
        
        self.week_label.setText(f"{week_text} ({stats['week_start']} ~ {stats['week_end']})")
        self.completed_label.setText(f"完成任务: {stats['completed_tasks']} 个")
        self.study_hours_label.setText(f"学习时长: {stats['total_study_hours']:.1f} 小时")
        
        subjects = stats['subjects']
        self.stats_table.setRowCount(len(subjects))
        
        subject_names = []
        study_hours = []
        total_hours = stats['total_study_hours'] or 1
        
        for row, subject_data in enumerate(subjects):
            subject_names.append(subject_data['subject'])
            study_hours.append(subject_data['study_hours'])
            
            self.stats_table.setItem(row, 0, QTableWidgetItem(subject_data['subject']))
            self.stats_table.setItem(row, 1, QTableWidgetItem(str(subject_data['task_count'])))
            self.stats_table.setItem(row, 2, QTableWidgetItem(f"{subject_data['study_hours']:.1f}"))
            
            percentage = (subject_data['study_hours'] / total_hours * 100) if total_hours > 0 else 0
            self.stats_table.setItem(row, 3, QTableWidgetItem(f"{percentage:.1f}%"))
        
        self.plot_chart(subject_names, study_hours)
    
    def plot_chart(self, labels, values):
        self.figure.clear()
        
        ax = self.figure.add_subplot(111)
        
        if labels and sum(values) > 0:
            colors = ['#4CAF50', '#2196F3', '#FF9800', '#9C27B0', '#F44336', '#00BCD4']
            colors = colors * (len(labels) // len(colors) + 1)
            
            wedges, texts, autotexts = ax.pie(
                values,
                labels=labels,
                autopct='%1.1f%%',
                colors=colors[:len(labels)],
                startangle=90
            )
            ax.axis('equal')
            
            for text in texts:
                text.set_fontsize(10)
            for autotext in autotexts:
                autotext.set_fontsize(10)
        else:
            ax.text(
                0.5, 0.5, "暂无数据",
                horizontalalignment='center',
                verticalalignment='center',
                transform=ax.transAxes,
                fontsize=14,
                color='#757575'
            )
            ax.axis('off')
        
        self.figure.tight_layout()
        self.canvas.draw()
    
    def previous_week(self):
        self.week_offset -= 1
        self.refresh_data()
    
    def next_week(self):
        if self.week_offset < 0:
            self.week_offset += 1
            self.refresh_data()


class RecycleBinWidget(QWidget):
    task_restored = pyqtSignal()
    task_permanently_deleted = pyqtSignal()
    
    def __init__(self, parent=None, db_manager: DatabaseManager = None):
        super().__init__(parent)
        self.db = db_manager or DatabaseManager()
        self.init_ui()
        self.refresh_data()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        header_layout = QHBoxLayout()
        
        header_label = QLabel("🗑️ 回收站")
        header_label.setProperty("class", "header")
        header_layout.addWidget(header_label)
        
        header_layout.addStretch()
        
        empty_btn = QPushButton("清空回收站")
        empty_btn.setProperty("class", "danger")
        empty_btn.clicked.connect(self.empty_recycle_bin)
        header_layout.addWidget(empty_btn)
        
        refresh_btn = QPushButton("刷新")
        refresh_btn.clicked.connect(self.refresh_data)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        self.tasks_table = QTableWidget()
        self.tasks_table.setColumnCount(7)
        self.tasks_table.setHorizontalHeaderLabels([
            "ID", "科目", "任务内容", "截止日期", "删除时间", "状态", "操作"
        ])
        self.tasks_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.tasks_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.tasks_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.tasks_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.tasks_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        self.tasks_table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)
        self.tasks_table.horizontalHeader().setSectionResizeMode(6, QHeaderView.ResizeToContents)
        
        layout.addWidget(self.tasks_table)
    
    def refresh_data(self):
        tasks = self.db.get_deleted_tasks()
        self.tasks_table.setRowCount(len(tasks))
        
        for row, task in enumerate(tasks):
            self.tasks_table.setItem(row, 0, QTableWidgetItem(str(task['id'])))
            self.tasks_table.setItem(row, 1, QTableWidgetItem(task['subject']))
            self.tasks_table.setItem(row, 2, QTableWidgetItem(task['content'][:50]))
            self.tasks_table.setItem(row, 3, QTableWidgetItem(task['deadline']))
            self.tasks_table.setItem(row, 4, QTableWidgetItem(task['deleted_at'] or ""))
            
            status = "已完成" if task['is_completed'] else "未完成"
            status_item = QTableWidgetItem(status)
            if task['is_completed']:
                status_item.setForeground(QBrush(QColor('#4CAF50')))
            self.tasks_table.setItem(row, 5, status_item)
            
            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(2, 2, 2, 2)
            btn_layout.setSpacing(5)
            
            restore_btn = QPushButton("恢复")
            restore_btn.setProperty("class", "info")
            restore_btn.setMinimumWidth(60)
            restore_btn.clicked.connect(lambda checked, t=task['id']: self.restore_task(t))
            btn_layout.addWidget(restore_btn)
            
            delete_btn = QPushButton("永久删除")
            delete_btn.setProperty("class", "danger")
            delete_btn.setMinimumWidth(70)
            delete_btn.clicked.connect(lambda checked, t=task['id']: self.permanent_delete_task(t))
            btn_layout.addWidget(delete_btn)
            
            btn_layout.addStretch()
            self.tasks_table.setCellWidget(row, 6, btn_widget)
    
    def restore_task(self, task_id):
        reply = QMessageBox.question(
            self, "确认恢复",
            "确定要恢复这个任务吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.db.restore_task(task_id)
            self.refresh_data()
            self.task_restored.emit()
            QMessageBox.information(self, "成功", "任务已恢复")
    
    def permanent_delete_task(self, task_id):
        reply = QMessageBox.question(
            self, "确认永久删除",
            "此操作将永久删除任务及其所有学习记录，无法恢复！\n确定要继续吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.db.delete_task(task_id, permanent=True)
            self.refresh_data()
            self.task_permanently_deleted.emit()
            QMessageBox.information(self, "成功", "任务已永久删除")
    
    def empty_recycle_bin(self):
        tasks = self.db.get_deleted_tasks()
        if not tasks:
            QMessageBox.information(self, "提示", "回收站是空的")
            return
        
        reply = QMessageBox.question(
            self, "确认清空",
            f"此操作将永久删除 {len(tasks)} 个任务及其所有学习记录，无法恢复！\n确定要继续吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            for task in tasks:
                self.db.delete_task(task['id'], permanent=True)
            self.refresh_data()
            self.task_permanently_deleted.emit()
            QMessageBox.information(self, "成功", "回收站已清空")


class TaskListWidget(QWidget):
    task_updated = pyqtSignal()
    
    def __init__(self, parent=None, db_manager: DatabaseManager = None):
        super().__init__(parent)
        self.db = db_manager or DatabaseManager()
        self.task_manager = TaskManager(self.db)
        self.init_ui()
        self.refresh_tasks()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        header_layout = QHBoxLayout()
        
        header_label = QLabel("📋 任务列表")
        header_label.setProperty("class", "header")
        header_layout.addWidget(header_label)
        
        header_layout.addStretch()
        
        add_btn = QPushButton("➕ 添加任务")
        add_btn.clicked.connect(self.add_task)
        header_layout.addWidget(add_btn)
        
        refresh_btn = QPushButton("🔄 刷新")
        refresh_btn.clicked.connect(self.refresh_tasks)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        
        self.tasks_container = QWidget()
        self.tasks_layout = QVBoxLayout(self.tasks_container)
        self.tasks_layout.setSpacing(10)
        self.tasks_layout.setAlignment(Qt.AlignTop)
        
        scroll_area.setWidget(self.tasks_container)
        layout.addWidget(scroll_area)
    
    def refresh_tasks(self):
        while self.tasks_layout.count():
            item = self.tasks_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        tasks = self.task_manager.get_sorted_active_tasks()
        
        if not tasks:
            empty_label = QLabel("暂无任务，点击\"添加任务\"创建新任务")
            empty_label.setProperty("class", "subtitle")
            empty_label.setAlignment(Qt.AlignCenter)
            empty_label.setStyleSheet("padding: 50px;")
            self.tasks_layout.addWidget(empty_label)
            return
        
        for task in tasks:
            task_card = self.create_task_card(task)
            self.tasks_layout.addWidget(task_card)
        
        self.tasks_layout.addStretch()
    
    def create_task_card(self, task: Dict[str, Any]) -> QFrame:
        card = QFrame()
        card.setProperty("class", "task-card")
        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        
        status_info = task.get('status_info', {})
        
        if status_info.get('is_overdue'):
            card.setStyleSheet("""
                QFrame {
                    background-color: white;
                    border: 2px solid #f44336;
                    border-left: 4px solid #f44336;
                    border-radius: 8px;
                    padding: 15px;
                }
            """)
        elif status_info.get('is_today'):
            card.setStyleSheet("""
                QFrame {
                    background-color: white;
                    border: 2px solid #ff9800;
                    border-left: 4px solid #ff9800;
                    border-radius: 8px;
                    padding: 15px;
                }
            """)
        elif task.get('is_completed'):
            card.setStyleSheet("""
                QFrame {
                    background-color: #fafafa;
                    border: 1px solid #e0e0e0;
                    border-left: 4px solid #4CAF50;
                    border-radius: 8px;
                    padding: 15px;
                }
            """)
        elif status_info.get('is_high_priority'):
            card.setStyleSheet("""
                QFrame {
                    background-color: white;
                    border: 1px solid #e0e0e0;
                    border-left: 4px solid #e91e63;
                    border-radius: 8px;
                    padding: 15px;
                }
            """)
        
        layout = QVBoxLayout(card)
        layout.setSpacing(10)
        
        top_layout = QHBoxLayout()
        
        badge_layout = QHBoxLayout()
        badge_layout.setSpacing(5)
        
        if task.get('is_completed'):
            badge = QLabel("✓ 已完成")
            badge.setStyleSheet("""
                QLabel {
                    background-color: #e8f5e9;
                    color: #2e7d32;
                    padding: 3px 10px;
                    border-radius: 10px;
                    font-weight: bold;
                    font-size: 11px;
                }
            """)
            badge_layout.addWidget(badge)
        
        if status_info.get('is_overdue'):
            badge = QLabel("⚠️ 已逾期")
            badge.setStyleSheet("""
                QLabel {
                    background-color: #ffebee;
                    color: #c62828;
                    padding: 3px 10px;
                    border-radius: 10px;
                    font-weight: bold;
                    font-size: 11px;
                }
            """)
            badge_layout.addWidget(badge)
        
        if status_info.get('is_today'):
            badge = QLabel("📅 今天到期")
            badge.setStyleSheet("""
                QLabel {
                    background-color: #fff3e0;
                    color: #e65100;
                    padding: 3px 10px;
                    border-radius: 10px;
                    font-weight: bold;
                    font-size: 11px;
                }
            """)
            badge_layout.addWidget(badge)
        
        if status_info.get('is_soon') and not status_info.get('is_today'):
            badge = QLabel("⏰ 即将到期")
            badge.setStyleSheet("""
                QLabel {
                    background-color: #fff8e1;
                    color: #f57f17;
                    padding: 3px 10px;
                    border-radius: 10px;
                    font-weight: bold;
                    font-size: 11px;
                }
            """)
            badge_layout.addWidget(badge)
        
        if status_info.get('is_high_priority'):
            badge = QLabel("🔥 高优先级")
            badge.setStyleSheet("""
                QLabel {
                    background-color: #fce4ec;
                    color: #c2185b;
                    padding: 3px 10px;
                    border-radius: 10px;
                    font-weight: bold;
                    font-size: 11px;
                }
            """)
            badge_layout.addWidget(badge)
        
        badge_layout.addStretch()
        top_layout.addLayout(badge_layout)
        
        subject_label = QLabel(f"【{task['subject']}】")
        subject_label.setStyleSheet("""
            QLabel {
                font-weight: bold;
                font-size: 14px;
                color: #4CAF50;
            }
        """)
        top_layout.addWidget(subject_label)
        
        layout.addLayout(top_layout)
        
        content_label = QLabel(task['content'])
        content_label.setWordWrap(True)
        content_label.setStyleSheet("font-size: 14px;")
        if task.get('is_completed'):
            content_label.setStyleSheet("font-size: 14px; text-decoration: line-through; color: #9e9e9e;")
        layout.addWidget(content_label)
        
        info_layout = QHBoxLayout()
        
        deadline_text = f"截止: {task['deadline']}"
        if status_info.get('days_remaining') is not None and not task.get('is_completed'):
            if status_info['days_remaining'] < 0:
                deadline_text += f" (逾期 {abs(status_info['days_remaining'])} 天)"
            elif status_info['days_remaining'] == 0:
                deadline_text += " (今天)"
            else:
                deadline_text += f" (剩余 {status_info['days_remaining']} 天)"
        
        deadline_label = QLabel(deadline_text)
        deadline_label.setStyleSheet("color: #757575;")
        info_layout.addWidget(deadline_label)
        
        hours_label = QLabel(f"预计: {task['estimated_hours']:.1f}小时")
        hours_label.setStyleSheet("color: #757575;")
        info_layout.addWidget(hours_label)
        
        study_hours = task.get('total_study_hours', 0)
        study_label = QLabel(f"已学: {study_hours:.1f}小时")
        study_label.setStyleSheet("color: #757575;")
        info_layout.addWidget(study_label)
        
        info_layout.addStretch()
        layout.addLayout(info_layout)
        
        if task.get('prerequisite_ids'):
            prereq_label = QLabel(f"📎 前置任务: {len(task['prerequisite_ids'])} 个")
            prereq_label.setStyleSheet("color: #9e9e9e; font-size: 11px;")
            layout.addWidget(prereq_label)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        record_btn = QPushButton("📚 记录")
        record_btn.setProperty("class", "info")
        record_btn.setMinimumWidth(70)
        record_btn.clicked.connect(lambda checked, t=task['id']: self.open_study_records(t))
        btn_layout.addWidget(record_btn)
        
        edit_btn = QPushButton("✏️ 编辑")
        edit_btn.setProperty("class", "secondary")
        edit_btn.setMinimumWidth(70)
        edit_btn.clicked.connect(lambda checked, t=task['id']: self.edit_task(t))
        btn_layout.addWidget(edit_btn)
        
        if not task.get('is_completed'):
            complete_btn = QPushButton("✓ 完成")
            complete_btn.setMinimumWidth(70)
            complete_btn.clicked.connect(lambda checked, t=task['id']: self.complete_task(t))
            btn_layout.addWidget(complete_btn)
        else:
            uncomplete_btn = QPushButton("↩️ 撤销")
            uncomplete_btn.setProperty("class", "warning")
            uncomplete_btn.setMinimumWidth(70)
            uncomplete_btn.clicked.connect(lambda checked, t=task['id']: self.uncomplete_task(t))
            btn_layout.addWidget(uncomplete_btn)
        
        delete_btn = QPushButton("🗑️ 删除")
        delete_btn.setProperty("class", "danger")
        delete_btn.setMinimumWidth(70)
        delete_btn.clicked.connect(lambda checked, t=task['id']: self.delete_task(t))
        btn_layout.addWidget(delete_btn)
        
        layout.addLayout(btn_layout)
        
        return card
    
    def add_task(self):
        dialog = TaskDialog(self, db_manager=self.db)
        if dialog.exec_() == QDialog.Accepted:
            self.refresh_tasks()
            self.task_updated.emit()
    
    def edit_task(self, task_id: int):
        dialog = TaskDialog(self, task_id=task_id, db_manager=self.db)
        if dialog.exec_() == QDialog.Accepted:
            self.refresh_tasks()
            self.task_updated.emit()
    
    def complete_task(self, task_id: int):
        can_complete, message = self.task_manager.complete_task_with_check(task_id)
        if can_complete:
            QMessageBox.information(self, "成功", message)
            self.refresh_tasks()
            self.task_updated.emit()
        else:
            QMessageBox.warning(self, "无法完成", message)
    
    def uncomplete_task(self, task_id: int):
        self.db.uncomplete_task(task_id)
        self.refresh_tasks()
        self.task_updated.emit()
    
    def delete_task(self, task_id: int):
        reply = QMessageBox.question(
            self, "确认删除",
            "确定要删除这个任务吗？\n任务将移至回收站，可以恢复。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.db.delete_task(task_id)
            self.refresh_tasks()
            self.task_updated.emit()
            QMessageBox.information(self, "成功", "任务已移至回收站")
    
    def open_study_records(self, task_id: int):
        dialog = StudyRecordDialog(self, task_id=task_id, db_manager=self.db)
        dialog.exec_()
        self.refresh_tasks()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = DatabaseManager()
        self.task_manager = TaskManager(self.db)
        self.stats_manager = StatisticsManager(self.db)
        self.import_export_manager = ImportExportManager(self.db)
        
        self.init_ui()
        self.show_startup_reminder()
    
    def init_ui(self):
        self.setWindowTitle("📚 学习计划提醒系统")
        self.setMinimumSize(1200, 800)
        self.setStyleSheet(get_stylesheet())
        
        self.create_menu_bar()
        self.create_tool_bar()
        self.create_central_widget()
        self.create_status_bar()
    
    def create_menu_bar(self):
        menubar = self.menuBar()
        
        file_menu = menubar.addMenu("文件(&F)")
        
        import_action = QAction("导入数据...", self)
        import_action.setShortcut("Ctrl+I")
        import_action.triggered.connect(self.import_data)
        file_menu.addAction(import_action)
        
        export_action = QAction("导出数据...", self)
        export_action.setShortcut("Ctrl+E")
        export_action.triggered.connect(self.export_data)
        file_menu.addAction(export_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("退出", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        view_menu = menubar.addMenu("视图(&V)")
        
        refresh_action = QAction("刷新", self)
        refresh_action.setShortcut("F5")
        refresh_action.triggered.connect(self.refresh_all)
        view_menu.addAction(refresh_action)
        
        help_menu = menubar.addMenu("帮助(&H)")
        
        about_action = QAction("关于", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def create_tool_bar(self):
        toolbar = self.addToolBar("主工具栏")
        toolbar.setMovable(False)
        
        add_task_action = QAction("➕ 添加任务", self)
        add_task_action.triggered.connect(lambda: self.task_list_widget.add_task())
        toolbar.addAction(add_task_action)
        
        toolbar.addSeparator()
        
        refresh_action = QAction("🔄 刷新", self)
        refresh_action.triggered.connect(self.refresh_all)
        toolbar.addAction(refresh_action)
        
        toolbar.addSeparator()
        
        stats_action = QAction("📊 统计", self)
        stats_action.triggered.connect(lambda: self.tab_widget.setCurrentIndex(1))
        toolbar.addAction(stats_action)
        
        recycle_action = QAction("🗑️ 回收站", self)
        recycle_action.triggered.connect(lambda: self.tab_widget.setCurrentIndex(2))
        toolbar.addAction(recycle_action)
    
    def create_central_widget(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.reminder_widget = self.create_reminder_widget()
        layout.addWidget(self.reminder_widget)
        
        self.tab_widget = QTabWidget()
        self.tab_widget.setDocumentMode(True)
        
        self.task_list_widget = TaskListWidget(db_manager=self.db)
        self.task_list_widget.task_updated.connect(self.on_task_updated)
        self.tab_widget.addTab(self.task_list_widget, "📋 任务列表")
        
        self.stats_widget = StatisticsWidget(db_manager=self.db)
        self.tab_widget.addTab(self.stats_widget, "📊 统计分析")
        
        self.recycle_bin_widget = RecycleBinWidget(db_manager=self.db)
        self.recycle_bin_widget.task_restored.connect(self.on_task_updated)
        self.recycle_bin_widget.task_permanently_deleted.connect(self.on_task_updated)
        self.tab_widget.addTab(self.recycle_bin_widget, "🗑️ 回收站")
        
        layout.addWidget(self.tab_widget)
    
    def create_reminder_widget(self) -> QWidget:
        widget = QFrame()
        widget.setStyleSheet("""
            QFrame {
                background-color: #e8f5e9;
                border-bottom: 1px solid #c8e6c9;
                padding: 10px;
            }
        """)
        
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(20, 10, 20, 10)
        
        self.reminder_label = QLabel()
        self.reminder_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                font-weight: bold;
                color: #2e7d32;
            }
        """)
        layout.addWidget(self.reminder_label)
        
        layout.addStretch()
        
        today = datetime.now().strftime("%Y年%m月%d日 %A")
        date_label = QLabel(today)
        date_label.setStyleSheet("color: #558b2f; font-size: 13px;")
        layout.addWidget(date_label)
        
        return widget
    
    def create_status_bar(self):
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.update_status_bar()
    
    def update_status_bar(self):
        tasks = self.db.get_active_tasks()
        uncompleted = sum(1 for t in tasks if not t['is_completed'])
        completed = len(tasks) - uncompleted
        
        self.statusBar.showMessage(
            f"总任务: {len(tasks)} | 未完成: {uncompleted} | 已完成: {completed}"
        )
    
    def show_startup_reminder(self):
        reminder = self.task_manager.get_startup_reminder()
        
        message_parts = []
        
        if reminder['overdue_count'] > 0:
            message_parts.append(f"🔴 逾期任务: {reminder['overdue_count']} 个")
        
        if reminder['today_count'] > 0:
            message_parts.append(f"🟠 今日到期: {reminder['today_count']} 个")
        
        if message_parts:
            self.reminder_label.setText(" | ".join(message_parts))
        else:
            self.reminder_label.setText("✅ 暂无逾期或今日到期的任务")
        
        if reminder['overdue_count'] > 0 or reminder['today_count'] > 0:
            QMessageBox.information(
                self,
                "今日提醒",
                f"📋 学习计划提醒\n\n"
                f"🔴 逾期任务: {reminder['overdue_count']} 个\n"
                f"🟠 今日到期: {reminder['today_count']} 个\n"
                f"📝 待完成任务: {reminder['total_uncompleted']} 个\n\n"
                f"加油！合理安排时间，高效学习！💪"
            )
    
    def refresh_all(self):
        self.task_list_widget.refresh_tasks()
        self.stats_widget.refresh_data()
        self.recycle_bin_widget.refresh_data()
        self.update_status_bar()
        
        reminder = self.task_manager.get_startup_reminder()
        message_parts = []
        
        if reminder['overdue_count'] > 0:
            message_parts.append(f"🔴 逾期任务: {reminder['overdue_count']} 个")
        
        if reminder['today_count'] > 0:
            message_parts.append(f"🟠 今日到期: {reminder['today_count']} 个")
        
        if message_parts:
            self.reminder_label.setText(" | ".join(message_parts))
        else:
            self.reminder_label.setText("✅ 暂无逾期或今日到期的任务")
    
    def on_task_updated(self):
        self.refresh_all()
    
    def import_data(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self, "导入数据", "",
            "CSV文件 (*.csv);;所有文件 (*.*)"
        )
        
        if filepath:
            success, message = self.import_export_manager.import_from_csv(filepath)
            if success:
                QMessageBox.information(self, "导入成功", message)
                self.refresh_all()
            else:
                QMessageBox.warning(self, "导入失败", message)
    
    def export_data(self):
        filepath, _ = QFileDialog.getSaveFileName(
            self, "导出数据",
            f"study_plan_{datetime.now().strftime('%Y%m%d')}.csv",
            "CSV文件 (*.csv)"
        )
        
        if filepath:
            success, message = self.import_export_manager.export_to_csv(filepath)
            if success:
                QMessageBox.information(self, "导出成功", message)
            else:
                QMessageBox.warning(self, "导出失败", message)
    
    def show_about(self):
        QMessageBox.about(
            self,
            "关于学习计划提醒系统",
            """
            📚 学习计划提醒系统 v1.0
            
            功能特点:
            ✅ 任务管理（增删改查）
            ✅ 智能排序与提醒
            ✅ 任务依赖关系
            ✅ 学习记录追踪
            ✅ 统计分析与图表
            ✅ 数据导入导出
            ✅ 回收站机制
            
            技术栈:
            - Python 3
            - PyQt5
            - SQLite
            - Matplotlib
            
            祝您学习进步！💪
            """
        )


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    font = QFont("Microsoft YaHei", 9)
    app.setFont(font)
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
