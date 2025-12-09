from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QPushButton, QLabel, QMessageBox,
    QFileDialog, QListWidget, QListWidgetItem
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon

from core.quest_wizard import QuestWizard
from core.database import Database
from core.template_engine import TemplateEngine
from core.gamification import GamificationSystem
from core.map_editor import MapEditor


class MainWindow(QMainWindow):
    """
    Главное окно приложения Квест-Мастер.
    Интегрирует все модули системы.
    """
    
    def __init__(self):
        super().__init__()
        
        # Инициализация компонентов
        self.db = Database()
        self.template_engine = TemplateEngine()
        self.gamification = GamificationSystem()
        
        # Текущий выбранный квест
        self.current_quest_id = None
        
        self.init_ui()
        self.load_quests()
    
    def init_ui(self):
        """Инициализация интерфейса"""
        self.setWindowTitle("🎮 Квест-Мастер: Генератор Приключений")
        self.setGeometry(100, 100, 1200, 800)
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Главный layout
        main_layout = QHBoxLayout()
        
        # Левая панель - список квестов
        left_panel = self._create_left_panel()
        main_layout.addWidget(left_panel, 1)
        
        # Правая панель - табы
        right_panel = self._create_right_panel()
        main_layout.addWidget(right_panel, 2)
        
        central_widget.setLayout(main_layout)
        
        # Строка состояния
        self.statusBar().showMessage("Готов к созданию квестов!")
        
        # Применяем стили
        self._apply_styles()
    
    def _create_left_panel(self) -> QWidget:
        """Создает левую панель со списком квестов"""
        panel = QWidget()
        layout = QVBoxLayout()
        
        # Заголовок
        header = QLabel("📚 Мои квесты")
        header.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            padding: 10px;
            background-color: #3498db;
            color: white;
            border-radius: 5px;
        """)
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header)
        
        # Список квестов
        self.quest_list = QListWidget()
        self.quest_list.itemClicked.connect(self._on_quest_selected)
        layout.addWidget(self.quest_list)
        
        # Кнопки управления
        btn_layout = QVBoxLayout()
        
        refresh_btn = QPushButton("🔄 Обновить")
        refresh_btn.clicked.connect(self.load_quests)
        btn_layout.addWidget(refresh_btn)
        
        delete_btn = QPushButton("🗑️ Удалить")
        delete_btn.clicked.connect(self._delete_quest)
        btn_layout.addWidget(delete_btn)
        
        layout.addLayout(btn_layout)
        
        # Статистика
        self.stats_label = QLabel()
        self.stats_label.setStyleSheet("""
            padding: 10px;
            background-color: #ecf0f1;
            border-radius: 5px;
            font-size: 12px;
        """)
        self._update_stats()
        layout.addWidget(self.stats_label)
        
        panel.setLayout(layout)
        return panel
    
    def _create_right_panel(self) -> QWidget:
        """Создает правую панель с табами"""
        panel = QWidget()
        layout = QVBoxLayout()
        
        # Информация о пользователе
        self.user_info = QLabel()
        self._update_user_info()
        self.user_info.setStyleSheet("""
            padding: 15px;
            background-color: #2ecc71;
            color: white;
            font-size: 14px;
            font-weight: bold;
            border-radius: 5px;
        """)
        layout.addWidget(self.user_info)
        
        # Табы
        self.tabs = QTabWidget()
        
        # Таб 1: Создание квеста
        self.quest_wizard = QuestWizard()
        self.quest_wizard.quest_created.connect(self._on_quest_created)
        self.tabs.addTab(self.quest_wizard, "✨ Создать квест")
        
        # Таб 2: Экспорт
        export_tab = self._create_export_tab()
        self.tabs.addTab(export_tab, "📤 Экспорт")
        
        # Таб 3: История версий
        versions_tab = self._create_versions_tab()
        self.tabs.addTab(versions_tab, "📜 Версии")
        
        # Таб 4: Редактор карт
        self.map_editor = MapEditor()
        self.map_editor.map_saved.connect(self._on_map_saved)
        self.tabs.addTab(self.map_editor, "🗺️ Редактор карт")
        
        layout.addWidget(self.tabs)
        
        panel.setLayout(layout)
        return panel
    
    def _create_export_tab(self) -> QWidget:
        """Создает вкладку экспорта"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Заголовок
        title = QLabel("📤 Экспорт квеста в документы")
        title.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        layout.addWidget(title)
        
        # Информация
        info = QLabel(
            "Выберите квест из списка слева,\n"
            "затем нажмите на нужный формат экспорта:"
        )
        info.setStyleSheet("padding: 10px; color: #7f8c8d;")
        layout.addWidget(info)
        
        # Кнопки экспорта
        export_layout = QVBoxLayout()
        
        # HTML экспорт
        html_group = QWidget()
        html_layout = QHBoxLayout()
        
        html_royal_btn = QPushButton("👑 Royal Decree (HTML)")
        html_royal_btn.clicked.connect(lambda: self._export_quest("royal_decree", "html"))
        html_layout.addWidget(html_royal_btn)
        
        html_guild_btn = QPushButton("⚔️ Guild Contract (HTML)")
        html_guild_btn.clicked.connect(lambda: self._export_quest("guild_contract", "html"))
        html_layout.addWidget(html_guild_btn)
        
        html_scroll_btn = QPushButton("🔮 Ancient Scroll (HTML)")
        html_scroll_btn.clicked.connect(lambda: self._export_quest("ancient_scroll", "html"))
        html_layout.addWidget(html_scroll_btn)
        
        html_group.setLayout(html_layout)
        export_layout.addWidget(html_group)
        
        # PDF экспорт
        pdf_group = QWidget()
        pdf_layout = QHBoxLayout()
        
        pdf_royal_btn = QPushButton("👑 Royal Decree (PDF)")
        pdf_royal_btn.clicked.connect(lambda: self._export_quest("royal_decree", "pdf"))
        pdf_layout.addWidget(pdf_royal_btn)
        
        pdf_guild_btn = QPushButton("⚔️ Guild Contract (PDF)")
        pdf_guild_btn.clicked.connect(lambda: self._export_quest("guild_contract", "pdf"))
        pdf_layout.addWidget(pdf_guild_btn)
        
        pdf_scroll_btn = QPushButton("🔮 Ancient Scroll (PDF)")
        pdf_scroll_btn.clicked.connect(lambda: self._export_quest("ancient_scroll", "pdf"))
        pdf_layout.addWidget(pdf_scroll_btn)
        
        pdf_group.setLayout(pdf_layout)
        export_layout.addWidget(pdf_group)
        
        # DOCX экспорт
        docx_btn = QPushButton("📄 Экспорт в DOCX")
        docx_btn.clicked.connect(lambda: self._export_quest("", "docx"))
        docx_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                font-size: 14px;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        export_layout.addWidget(docx_btn)
        
        layout.addLayout(export_layout)
        layout.addStretch()
        
        tab.setLayout(layout)
        return tab
    
    def _create_versions_tab(self) -> QWidget:
        """Создает вкладку истории версий"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Заголовок
        title = QLabel("📜 История версий квеста")
        title.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        layout.addWidget(title)
        
        # Список версий
        self.versions_list = QListWidget()
        layout.addWidget(self.versions_list)
        
        # Кнопка обновления
        refresh_btn = QPushButton("🔄 Загрузить версии")
        refresh_btn.clicked.connect(self._load_versions)
        layout.addWidget(refresh_btn)
        
        tab.setLayout(layout)
        return tab
    
    def load_quests(self):
        """Загружает список квестов из БД"""
        self.quest_list.clear()
        quests = self.db.get_all_quests()
        
        for quest in quests:
            item = QListWidgetItem(
                f"🎯 {quest['title']} ({quest['difficulty']}) - {quest['reward']}💰"
            )
            item.setData(Qt.ItemDataRole.UserRole, quest['id'])
            self.quest_list.addItem(item)
        
        self._update_stats()
    
    def _on_quest_selected(self, item: QListWidgetItem):
        """Обработчик выбора квеста из списка"""
        self.current_quest_id = item.data(Qt.ItemDataRole.UserRole)
        self.statusBar().showMessage(f"Выбран квест ID: {self.current_quest_id}")
    
    def _on_quest_created(self, quest_data: dict):
        """Обработчик создания нового квеста"""
        # Сохраняем в БД
        quest_id = self.db.add_quest(
            title=quest_data['title'],
            difficulty=quest_data['difficulty'],
            reward=quest_data['reward'],
            description=quest_data['description'],
            deadline=quest_data['deadline']
        )
        
        if quest_id:
            # Добавляем XP
            xp_gained = 3  # За создание квеста
            self.gamification.add_xp(xp_gained)
            
            # Обновляем список
            self.load_quests()
            
            # Обновляем информацию о пользователе
            self._update_user_info()
            
            self.statusBar().showMessage(
                f"✅ Квест создан! +{xp_gained} XP"
            )
    
    def _delete_quest(self):
        """Удаляет выбранный квест"""
        if not self.current_quest_id:
            QMessageBox.warning(self, "Ошибка", "Выберите квест для удаления!")
            return
        
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            "Вы уверены, что хотите удалить этот квест?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.db.delete_quest(self.current_quest_id)
            self.current_quest_id = None
            self.load_quests()
            self.statusBar().showMessage("🗑️ Квест удален")
    
    def _export_quest(self, template: str, format_type: str):
        """Экспортирует квест в выбранный формат"""
        if not self.current_quest_id:
            QMessageBox.warning(self, "Ошибка", "Выберите квест для экспорта!")
            return
        
        # Получаем данные квеста
        quest = self.db.get_quest(self.current_quest_id)
        if not quest:
            return
        
        # Выбор пути сохранения
        extensions = {
            "html": "HTML Files (*.html)",
            "pdf": "PDF Files (*.pdf)",
            "docx": "Word Documents (*.docx)"
        }
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить файл",
            f"{quest['title']}.{format_type}",
            extensions.get(format_type, "All Files (*)")
        )
        
        if not file_path:
            return
        
        # Экспорт
        success = False
        if format_type == "html":
            success = self.template_engine.export_to_html(template, quest, file_path)
        elif format_type == "pdf":
            success = self.template_engine.export_to_pdf(template, quest, file_path)
        elif format_type == "docx":
            success = self.template_engine.export_to_docx(quest, file_path)
        
        if success:
            # Добавляем XP за экспорт
            xp_gained = 2
            self.gamification.add_xp(xp_gained)
            self._update_user_info()
            
            QMessageBox.information(
                self,
                "Успех!",
                f"Квест экспортирован!\n+{xp_gained} XP"
            )
    
    def _load_versions(self):
        """Загружает версии выбранного квеста"""
        if not self.current_quest_id:
            QMessageBox.warning(self, "Ошибка", "Выберите квест для просмотра версий!")
            return
        
        self.versions_list.clear()
        versions = self.db.get_quest_versions(self.current_quest_id)
        
        for version in versions:
            item_text = (
                f"Версия {version['version']} | "
                f"Награда: {version['reward']}💰 | "
                f"Дата: {version['created_at']}"
            )
            self.versions_list.addItem(item_text)
        
        if not versions:
            self.versions_list.addItem("История версий пуста")
    
    def _update_stats(self):
        """Обновляет статистику"""
        stats = self.db.get_statistics()
        
        stats_text = (
            f"📊 Статистика:\n"
            f"Всего квестов: {stats.get('total_quests', 0)}\n"
            f"Средняя награда: {stats.get('avg_reward', 0):.0f}💰"
        )
        self.stats_label.setText(stats_text)
    
    def _update_user_info(self):
        """Обновляет информацию о пользователе"""
        level = self.gamification.get_level()
        xp = self.gamification.get_xp()
        
        self.user_info.setText(
            f"👤 Мастер квестов | Уровень: {level} | XP: {xp}"
        )
    
    def _on_map_saved(self, filepath: str):
        """Обработчик сохранения карты"""
        # Добавляем XP за сохранение карты
        xp_gained = 5
        self.gamification.add_xp(xp_gained)
        
        # Обновляем информацию о пользователе
        self._update_user_info()
        
        self.statusBar().showMessage(
            f"✅ Карта сохранена! +{xp_gained} XP"
        )
    
    def _apply_styles(self):
        """Применяет глобальные стили"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #ecf0f1;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
            QListWidget {
                background-color: white;
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                padding: 5px;
            }
            QTabWidget::pane {
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                background-color: white;
            }
        """)
    
    def closeEvent(self, event):
        """Обработчик закрытия окна"""
        self.db.close()
        event.accept()


# Запуск приложения
if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())