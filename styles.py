STYLE_SHEET = """
/* 全局样式 */
QMainWindow {
    background-color: #f5f7fa;
}

QWidget {
    font-family: "Microsoft YaHei", "Segoe UI", Arial, sans-serif;
    font-size: 13px;
}

/* 按钮样式 */
QPushButton {
    background-color: #4CAF50;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-weight: bold;
    min-width: 80px;
}

QPushButton:hover {
    background-color: #45a049;
}

QPushButton:pressed {
    background-color: #3d8b40;
}

QPushButton:disabled {
    background-color: #cccccc;
    color: #666666;
}

QPushButton[class="danger"] {
    background-color: #f44336;
}

QPushButton[class="danger"]:hover {
    background-color: #d32f2f;
}

QPushButton[class="warning"] {
    background-color: #ff9800;
}

QPushButton[class="warning"]:hover {
    background-color: #f57c00;
}

QPushButton[class="info"] {
    background-color: #2196F3;
}

QPushButton[class="info"]:hover {
    background-color: #1976D2;
}

QPushButton[class="secondary"] {
    background-color: #757575;
}

QPushButton[class="secondary"]:hover {
    background-color: #616161;
}

/* 输入框样式 */
QLineEdit, QTextEdit, QDateEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    border: 2px solid #e0e0e0;
    border-radius: 4px;
    padding: 8px 12px;
    background-color: white;
    min-height: 20px;
}

QLineEdit:focus, QTextEdit:focus, QDateEdit:focus, 
QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
    border-color: #4CAF50;
}

QComboBox::drop-down {
    border: none;
    width: 30px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 5px solid #757575;
    margin-right: 10px;
}

QComboBox QAbstractItemView {
    background-color: white;
    border: 1px solid #e0e0e0;
    border-radius: 4px;
    selection-background-color: #4CAF50;
    selection-color: white;
    outline: none;
}

QComboBox QAbstractItemView::item {
    padding: 8px 15px;
    min-height: 25px;
}

QComboBox QAbstractItemView::item:selected {
    background-color: #4CAF50;
    color: white;
}

QComboBox QAbstractItemView::item:hover {
    background-color: #e8f5e9;
    color: #2e7d32;
}

/* 列表和表格样式 */
QListWidget, QTableWidget {
    border: 1px solid #e0e0e0;
    border-radius: 4px;
    background-color: white;
    outline: none;
}

QListWidget::item {
    padding: 10px;
    border-bottom: 1px solid #f0f0f0;
}

QListWidget::item:selected {
    background-color: #e8f5e9;
    color: #2e7d32;
}

QListWidget::item:hover {
    background-color: #f5f5f5;
}

QTableWidget {
    gridline-color: #f0f0f0;
    selection-background-color: #e8f5e9;
    selection-color: #2e7d32;
}

QTableWidget::item {
    padding: 5px;
}

QHeaderView::section {
    background-color: #fafafa;
    border: none;
    border-bottom: 2px solid #e0e0e0;
    padding: 10px;
    font-weight: bold;
    color: #424242;
}

/* 分组框样式 */
QGroupBox {
    border: 2px solid #e0e0e0;
    border-radius: 6px;
    margin-top: 16px;
    padding-top: 10px;
    background-color: white;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 8px;
    color: #424242;
    font-weight: bold;
}

/* 标签样式 */
QLabel {
    color: #424242;
}

QLabel[class="header"] {
    font-size: 18px;
    font-weight: bold;
    color: #2e7d32;
}

QLabel[class="subtitle"] {
    font-size: 14px;
    color: #757575;
}

QLabel[class="badge"] {
    padding: 2px 8px;
    border-radius: 10px;
    font-weight: bold;
    font-size: 11px;
}

QLabel[class="badge-overdue"] {
    background-color: #ffebee;
    color: #c62828;
}

QLabel[class="badge-today"] {
    background-color: #fff3e0;
    color: #e65100;
}

QLabel[class="badge-soon"] {
    background-color: #fff8e1;
    color: #f57f17;
}

QLabel[class="badge-completed"] {
    background-color: #e8f5e9;
    color: #2e7d32;
}

QLabel[class="badge-high-priority"] {
    background-color: #fce4ec;
    color: #c2185b;
}

/* 滚动条样式 */
QScrollBar:vertical {
    border: none;
    background-color: #f5f5f5;
    width: 10px;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background-color: #bdbdbd;
    min-height: 30px;
    border-radius: 5px;
}

QScrollBar::handle:vertical:hover {
    background-color: #9e9e9e;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    border: none;
    background-color: #f5f5f5;
    height: 10px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal {
    background-color: #bdbdbd;
    min-width: 30px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #9e9e9e;
}

/* 选项卡样式 */
QTabWidget::pane {
    border: 1px solid #e0e0e0;
    border-radius: 4px;
    background-color: white;
}

QTabBar::tab {
    background-color: #f5f5f5;
    border: 1px solid #e0e0e0;
    border-bottom: none;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    padding: 10px 20px;
    margin-right: 2px;
    color: #757575;
}

QTabBar::tab:selected {
    background-color: white;
    color: #4CAF50;
    font-weight: bold;
}

QTabBar::tab:hover {
    background-color: #e0e0e0;
}

/* 菜单和工具栏样式 */
QMenuBar {
    background-color: #4CAF50;
    color: white;
}

QMenuBar::item {
    padding: 8px 16px;
    background-color: transparent;
}

QMenuBar::item:selected {
    background-color: #45a049;
}

QMenu {
    background-color: white;
    border: 1px solid #e0e0e0;
}

QMenu::item {
    padding: 8px 32px 8px 20px;
}

QMenu::item:selected {
    background-color: #e8f5e9;
    color: #2e7d32;
}

QToolBar {
    background-color: white;
    border-bottom: 1px solid #e0e0e0;
    padding: 5px;
    spacing: 5px;
}

QToolButton {
    border: none;
    padding: 8px 12px;
    border-radius: 4px;
    background-color: transparent;
}

QToolButton:hover {
    background-color: #f5f5f5;
}

QToolButton:pressed {
    background-color: #e0e0e0;
}

/* 消息框样式 */
QMessageBox {
    background-color: white;
}

/* 进度条样式 */
QProgressBar {
    border: none;
    background-color: #e0e0e0;
    border-radius: 4px;
    text-align: center;
    height: 20px;
}

QProgressBar::chunk {
    background-color: #4CAF50;
    border-radius: 4px;
}

/* 复选框和单选框样式 */
QCheckBox, QRadioButton {
    spacing: 8px;
}

QCheckBox::indicator, QRadioButton::indicator {
    width: 18px;
    height: 18px;
    border: 2px solid #e0e0e0;
    border-radius: 3px;
    background-color: white;
}

QCheckBox::indicator:checked, QRadioButton::indicator:checked {
    background-color: #4CAF50;
    border-color: #4CAF50;
}

QCheckBox::indicator:hover, QRadioButton::indicator:hover {
    border-color: #4CAF50;
}

QRadioButton::indicator {
    border-radius: 9px;
}

/* 滑块样式 */
QSlider::groove:horizontal {
    border: none;
    height: 4px;
    background-color: #e0e0e0;
    border-radius: 2px;
}

QSlider::handle:horizontal {
    background-color: #4CAF50;
    border: none;
    width: 16px;
    height: 16px;
    border-radius: 8px;
    margin: -6px 0;
}

QSlider::handle:horizontal:hover {
    background-color: #45a049;
}

/* 日期选择器样式 */
QCalendarWidget {
    background-color: white;
    border: 1px solid #e0e0e0;
    border-radius: 4px;
}

QCalendarWidget QToolButton {
    background-color: #4CAF50;
    color: white;
    border-radius: 4px;
    padding: 5px;
}

QCalendarWidget QToolButton:hover {
    background-color: #45a049;
}

QCalendarWidget QMenu {
    background-color: white;
}

QCalendarWidget QSpinBox {
    border: 1px solid #e0e0e0;
}

QCalendarWidget QTableView {
    selection-background-color: #4CAF50;
    selection-color: white;
}

/* 特殊提示框样式 */
QDialog {
    background-color: #f5f7fa;
}

/* 自定义任务卡片样式 */
QWidget[class="task-card"] {
    background-color: white;
    border: 1px solid #e0e0e0;
    border-radius: 8px;
    padding: 15px;
}

QWidget[class="task-card"][overdue="true"] {
    border-left: 4px solid #f44336;
}

QWidget[class="task-card"][today="true"] {
    border-left: 4px solid #ff9800;
}

QWidget[class="task-card"][priority="high"] {
    border-left: 4px solid #e91e63;
}

QWidget[class="task-card"][completed="true"] {
    border-left: 4px solid #4CAF50;
    background-color: #fafafa;
}
"""

DARK_STYLE_SHEET = """
/* 深色主题（待实现） */
"""


def get_stylesheet():
    return STYLE_SHEET
