from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QComboBox, QSpinBox, QTextEdit,
    QPushButton, QMessageBox, QGroupBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from datetime import datetime


class QuestWizard(QWidget):
    """
    Модуль Quest Wizard - форма для создания квестов.
    Включает валидацию всех полей.
    """
    
    # Сигнал для уведомления о создании квеста
    quest_created = pyqtSignal(dict)
    
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        """Инициализация интерфейса"""
        layout = QVBoxLayout()
        
        # Заголовок
        title_label = QLabel("🧙‍♂️ Генератор Квестов")
        title_label.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            color: #2c3e50;
            padding: 10px;
        """)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        # Группа основных параметров
        main_group = QGroupBox("📋 Основная информация")
        main_layout = QVBoxLayout()
        
        # Поле: Название квеста
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel("Название:"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Введите название квеста (макс. 50 символов)")
        self.name_input.setMaxLength(50)
        name_layout.addWidget(self.name_input)
        main_layout.addLayout(name_layout)
        
        # Поле: Сложность
        difficulty_layout = QHBoxLayout()
        difficulty_layout.addWidget(QLabel("Сложность:"))
        self.difficulty_combo = QComboBox()
        self.difficulty_combo.addItems(["Легкий", "Средний", "Сложный", "Эпический"])
        self.difficulty_combo.currentTextChanged.connect(self._on_difficulty_changed)
        difficulty_layout.addWidget(self.difficulty_combo)
        main_layout.addLayout(difficulty_layout)
        
        # Поле: Награда
        reward_layout = QHBoxLayout()
        reward_layout.addWidget(QLabel("Награда (золото):"))
        self.reward_spin = QSpinBox()
        self.reward_spin.setRange(10, 10000)
        self.reward_spin.setValue(100)
        self.reward_spin.setSuffix(" 💰")
        reward_layout.addWidget(self.reward_spin)
        main_layout.addLayout(reward_layout)
        
        main_group.setLayout(main_layout)
        layout.addWidget(main_group)
        
        # Группа описания
        desc_group = QGroupBox("📝 Описание квеста")
        desc_layout = QVBoxLayout()
        
        self.description_edit = QTextEdit()
        self.description_edit.setPlaceholderText(
            "Опишите квест подробно (минимум 50 слов, рекомендуется до 500 символов)..."
        )
        self.description_edit.setMinimumHeight(120)
        desc_layout.addWidget(self.description_edit)
        
        # Счетчик символов
        self.char_counter = QLabel("Символов: 0")
        self.char_counter.setStyleSheet("color: #7f8c8d; font-size: 12px;")
        self.description_edit.textChanged.connect(self._update_char_count)
        desc_layout.addWidget(self.char_counter)
        
        desc_group.setLayout(desc_layout)
        layout.addWidget(desc_group)
        
        # Группа дедлайна
        deadline_group = QGroupBox("⏰ Дедлайн (опционально)")
        deadline_layout = QHBoxLayout()
        
        self.deadline_input = QLineEdit()
        self.deadline_input.setPlaceholderText("Формат: ДД.ММ.ГГГГ ЧЧ:ММ (например: 31.12.2025 23:59)")
        deadline_layout.addWidget(self.deadline_input)
        
        deadline_group.setLayout(deadline_layout)
        layout.addWidget(deadline_group)
        
        # Кнопка создания
        create_btn = QPushButton("✨ Создать квест")
        create_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                font-size: 16px;
                font-weight: bold;
                padding: 12px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
        """)
        create_btn.clicked.connect(self._create_quest)
        layout.addWidget(create_btn)
        
        # Кнопка очистки
        clear_btn = QPushButton("🗑️ Очистить форму")
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                font-size: 14px;
                padding: 8px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        clear_btn.clicked.connect(self._clear_form)
        layout.addWidget(clear_btn)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def _on_difficulty_changed(self, difficulty: str):
        """
        Автоматически корректирует награду при изменении сложности.
        
        Args:
            difficulty: выбранная сложность
        """
        rewards = {
            "Легкий": 100,
            "Средний": 500,
            "Сложный": 2000,
            "Эпический": 5000
        }
        self.reward_spin.setValue(rewards.get(difficulty, 100))
    
    def _update_char_count(self):
        """Обновляет счетчик символов в описании"""
        text = self.description_edit.toPlainText()
        count = len(text)
        self.char_counter.setText(f"Символов: {count}")
        
        # Меняем цвет в зависимости от длины
        if count < 50:
            self.char_counter.setStyleSheet("color: #e74c3c; font-size: 12px;")
        elif count > 500:
            self.char_counter.setStyleSheet("color: #f39c12; font-size: 12px;")
        else:
            self.char_counter.setStyleSheet("color: #27ae60; font-size: 12px;")
    
    def _validate_quest(self) -> tuple[bool, str]:
        """
        Валидирует данные квеста.
        
        Returns:
            (успех, сообщение об ошибке)
        """
        # Проверка названия
        title = self.name_input.text().strip()
        if not title:
            return False, "❌ Название квеста не может быть пустым!"
        if len(title) > 50:
            return False, "❌ Название слишком длинное (максимум 50 символов)!"
        
        # Проверка описания
        description = self.description_edit.toPlainText().strip()
        if not description:
            return False, "❌ Описание квеста обязательно!"
        if len(description) < 50:
            return False, "❌ Описание слишком короткое (минимум 50 символов)!"
        
        # Проверка награды
        reward = self.reward_spin.value()
        if not (10 <= reward <= 10000):
            return False, "❌ Награда должна быть от 10 до 10000!"
        
        # Проверка дедлайна (если указан)
        deadline = self.deadline_input.text().strip()
        if deadline:
            try:
                # Пробуем распарсить дату
                datetime.strptime(deadline, "%d.%m.%Y %H:%M")
            except ValueError:
                return False, "❌ Неверный формат дедлайна! Используйте: ДД.ММ.ГГГГ ЧЧ:ММ"
        
        return True, ""
    
    def _create_quest(self):
        """Создает квест после валидации"""
        # Валидация
        valid, error_msg = self._validate_quest()
        if not valid:
            QMessageBox.warning(self, "Ошибка валидации", error_msg)
            return
        
        # Собираем данные квеста
        quest_data = {
            "title": self.name_input.text().strip(),
            "difficulty": self.difficulty_combo.currentText(),
            "reward": self.reward_spin.value(),
            "description": self.description_edit.toPlainText().strip(),
            "deadline": self.deadline_input.text().strip() or None,
            "created_at": datetime.now().strftime("%d.%m.%Y %H:%M")
        }
        
        # Отправляем сигнал
        self.quest_created.emit(quest_data)
        
        # Показываем успешное сообщение
        QMessageBox.information(
            self,
            "✅ Успех!",
            f"Квест '{quest_data['title']}' успешно создан!\n\n"
            f"Сложность: {quest_data['difficulty']}\n"
            f"Награда: {quest_data['reward']} золота"
        )
        
        # Очищаем форму
        self._clear_form()
    
    def _clear_form(self):
        """Очищает все поля формы"""
        self.name_input.clear()
        self.difficulty_combo.setCurrentIndex(0)
        self.reward_spin.setValue(100)
        self.description_edit.clear()
        self.deadline_input.clear()
    
    def load_quest(self, quest_data: dict):
        """
        Загружает данные квеста в форму для редактирования.
        
        Args:
            quest_data: словарь с данными квеста
        """
        self.name_input.setText(quest_data.get("title", ""))
        
        difficulty = quest_data.get("difficulty", "Легкий")
        index = self.difficulty_combo.findText(difficulty)
        if index >= 0:
            self.difficulty_combo.setCurrentIndex(index)
        
        self.reward_spin.setValue(quest_data.get("reward", 100))
        self.description_edit.setPlainText(quest_data.get("description", ""))
        self.deadline_input.setText(quest_data.get("deadline", ""))


# Тестирование виджета
if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    
    wizard = QuestWizard()
    wizard.setWindowTitle("Quest Wizard - Генератор Квестов")
    wizard.resize(600, 700)
    
    # Подключаем обработчик сигнала
    def on_quest_created(quest_data):
        print("\n=== СОЗДАН КВЕСТ ===")
        for key, value in quest_data.items():
            print(f"{key}: {value}")
    
    wizard.quest_created.connect(on_quest_created)
    
    wizard.show()
    sys.exit(app.exec())