import sqlite3
from datetime import datetime
from typing import Optional, List, Dict, Any


class Database:
    """
    Класс для работы с SQLite базой данных.
    Управляет квестами и их версиями.
    """
    
    def __init__(self, db_path: str = "quest_master.db"):
        """
        Инициализация подключения к БД.
        
        Args:
            db_path: путь к файлу базы данных
        """
        self.db_path = db_path
        self.connection = None
        self.cursor = None
        self._connect()
        self._create_tables()
    
    def _connect(self):
        """Устанавливает соединение с базой данных"""
        self.connection = sqlite3.connect(self.db_path)
        # Возвращать строки как словари (удобнее работать)
        self.connection.row_factory = sqlite3.Row
        self.cursor = self.connection.cursor()
    
    def _create_tables(self):
        """
        Создает таблицы если их нет.
        
        Таблица quests - основная информация о квестах
        Таблица quest_versions - история изменений квестов
        """
        # Таблица квестов
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS quests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT UNIQUE NOT NULL,
                difficulty TEXT CHECK(difficulty IN ('Легкий','Средний','Сложный','Эпический')) NOT NULL,
                reward INTEGER,
                description TEXT,
                deadline TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Таблица версий (для отслеживания изменений)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS quest_versions (
                id INTEGER PRIMARY KEY,
                quest_id INTEGER,
                version INTEGER,
                diff TEXT,
                reward INTEGER,
                description TEXT,
                created_at TIMESTAMP,
                FOREIGN KEY (quest_id) REFERENCES quests(id)
            )
        """)
        
        self.connection.commit()
    
    def add_quest(self, title: str, difficulty: str, reward: int, 
                  description: str, deadline: Optional[str] = None) -> Optional[int]:
        """
        Добавляет новый квест в базу данных.
        
        Args:
            title: название квеста (макс 50 символов)
            difficulty: сложность (Легкий/Средний/Сложный/Эпический)
            reward: награда в деньгах (10-10000)
            description: описание квеста
            deadline: дедлайн выполнения (опционально)
        
        Returns:
            ID созданного квеста или None если ошибка
        """
        try:
            # Валидация
            if not title or len(title) > 50:
                raise ValueError("Название должно быть от 1 до 50 символов")
            
            if difficulty not in ['Легкий', 'Средний', 'Сложный', 'Эпический']:
                raise ValueError("Неверная сложность")
            
            if not (10 <= reward <= 10000):
                raise ValueError("Награда должна быть от 10 до 10000")
            
            # Вставка
            self.cursor.execute("""
                INSERT INTO quests (title, difficulty, reward, description, deadline)
                VALUES (?, ?, ?, ?, ?)
            """, (title, difficulty, reward, description, deadline))
            
            self.connection.commit()
            
            # Возвращаем ID созданного квеста
            return self.cursor.lastrowid
            
        except sqlite3.IntegrityError:
            print(f"❌ Квест с названием '{title}' уже существует!")
            return None
        except Exception as e:
            print(f"❌ Ошибка при создании квеста: {e}")
            return None
    
    def get_quest(self, quest_id: int) -> Optional[Dict[str, Any]]:
        """
        Получает квест по ID.
        
        Args:
            quest_id: ID квеста
        
        Returns:
            Словарь с данными квеста или None
        """
        self.cursor.execute("SELECT * FROM quests WHERE id = ?", (quest_id,))
        row = self.cursor.fetchone()
        
        if row:
            return dict(row)  # Преобразуем Row в обычный словарь
        return None
    
    def get_all_quests(self) -> List[Dict[str, Any]]:
        """
        Получает все квесты из базы.
        
        Returns:
            Список словарей с квестами
        """
        self.cursor.execute("SELECT * FROM quests ORDER BY created_at DESC")
        rows = self.cursor.fetchall()
        return [dict(row) for row in rows]
    
    def update_quest(self, quest_id: int, **kwargs) -> bool:
        """
        Обновляет квест и сохраняет версию.
        
        Args:
            quest_id: ID квеста
            **kwargs: поля для обновления (title, difficulty, reward и т.д.)
        
        Returns:
            True если успешно, False если ошибка
        """
        try:
            # Получаем текущую версию квеста
            old_quest = self.get_quest(quest_id)
            if not old_quest:
                return False
            
            # Сохраняем старую версию
            self._save_version(quest_id, old_quest)
            
            # Формируем SQL запрос динамически
            fields = []
            values = []
            
            for key, value in kwargs.items():
                if key in ['title', 'difficulty', 'reward', 'description', 'deadline']:
                    fields.append(f"{key} = ?")
                    values.append(value)
            
            if not fields:
                return False
            
            values.append(quest_id)
            
            query = f"UPDATE quests SET {', '.join(fields)} WHERE id = ?"
            self.cursor.execute(query, values)
            self.connection.commit()
            
            return True
            
        except Exception as e:
            print(f"❌ Ошибка обновления: {e}")
            return False
    
    def _save_version(self, quest_id: int, quest_data: Dict[str, Any]):
        """
        Сохраняет версию квеста в таблицу quest_versions.
        
        Args:
            quest_id: ID квеста
            quest_data: данные квеста для сохранения
        """
        # Получаем номер последней версии
        self.cursor.execute(
            "SELECT MAX(version) FROM quest_versions WHERE quest_id = ?",
            (quest_id,)
        )
        result = self.cursor.fetchone()
        next_version = (result[0] or 0) + 1
        
        # Сохраняем версию
        self.cursor.execute("""
            INSERT INTO quest_versions 
            (quest_id, version, diff, reward, description, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            quest_id,
            next_version,
            quest_data.get('title', ''),
            quest_data.get('reward', 0),
            quest_data.get('description', ''),
            datetime.now().isoformat()
        ))
        
        self.connection.commit()
    
    def delete_quest(self, quest_id: int) -> bool:
        """
        Удаляет квест из базы данных.
        
        Args:
            quest_id: ID квеста
        
        Returns:
            True если успешно удален
        """
        try:
            # Удаляем сначала все версии
            self.cursor.execute("DELETE FROM quest_versions WHERE quest_id = ?", (quest_id,))
            # Затем сам квест
            self.cursor.execute("DELETE FROM quests WHERE id = ?", (quest_id,))
            self.connection.commit()
            return True
        except Exception as e:
            print(f"❌ Ошибка удаления: {e}")
            return False
    
    def get_quest_versions(self, quest_id: int) -> List[Dict[str, Any]]:
        """
        Получает все версии квеста.
        
        Args:
            quest_id: ID квеста
        
        Returns:
            Список версий
        """
        self.cursor.execute("""
            SELECT * FROM quest_versions 
            WHERE quest_id = ? 
            ORDER BY version DESC
        """, (quest_id,))
        
        rows = self.cursor.fetchall()
        return [dict(row) for row in rows]
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Получает статистику по квестам.
        
        Returns:
            Словарь со статистикой
        """
        stats = {}
        
        # Общее количество квестов
        self.cursor.execute("SELECT COUNT(*) as total FROM quests")
        result = self.cursor.fetchone()
        stats['total_quests'] = result[0] if result else 0
        
        # Количество по сложности
        self.cursor.execute("""
            SELECT difficulty, COUNT(*) as count 
            FROM quests 
            GROUP BY difficulty
        """)
        stats['by_difficulty'] = {}
        for row in self.cursor.fetchall():
            stats['by_difficulty'][row[0]] = row[1]
        
        # Средняя награда
        self.cursor.execute("SELECT AVG(reward) as avg_reward FROM quests")
        result = self.cursor.fetchone()
        stats['avg_reward'] = round(result[0], 2) if result and result[0] else 0
        
        return stats
    
    def close(self):
        """Закрывает соединение с базой данных"""
        if self.connection:
            self.connection.close()
    
    def __enter__(self):
        """Поддержка context manager (with statement)"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Автоматически закрывает соединение при выходе из контекста"""
        self.close()


# Пример использования
if __name__ == "__main__":
    # Создаем базу данных
    with Database() as db:
        # Добавляем тестовый квест
        quest_id = db.add_quest(
            title="Спасти принцессу",
            difficulty="Эпический",
            reward=5000,
            description="Злой дракон украл принцессу. Необходимо проникнуть в его логово.",
            deadline="2025-12-31 23:59:59"
        )
        
        if quest_id:
            print(f"✅ Квест создан с ID: {quest_id}")
            
            # Получаем квест
            quest = db.get_quest(quest_id)
            print(f"📜 Квест: {quest['title']}, награда: {quest['reward']} золота")
            
            # Обновляем квест
            db.update_quest(quest_id, reward=7000, description="Дракон стал злее!")
            print("✅ Квест обновлен!")
            
            # Смотрим версии
            versions = db.get_quest_versions(quest_id)
            print(f"📚 Версий квеста: {len(versions)}")
            
            # Статистика
            stats = db.get_statistics()
            print(f"📊 Статистика: {stats}")