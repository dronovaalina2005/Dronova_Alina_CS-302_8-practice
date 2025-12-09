import json
import os
from typing import Dict, Tuple, Optional, Union
from datetime import datetime


class GamificationSystem:
    """
    Система геймификации с уровнями и начислением XP.
    
    Уровни:
    - Ученик: 0 XP
    - Мастер нейромагии: 50 XP
    - Архимаг документов: 100 XP
    """
    
    # Уровни и требования XP
    LEVELS = {
        "Ученик": 0,
        "Мастер нейромагии": 50,
        "Архимаг документов": 100
    }
    
    # Награды за действия
    XP_REWARDS = {
        "create_quest": 3,           # Создание квеста
        "export_pdf": 2,             # Экспорт в PDF
        "export_docx": 2,            # Экспорт в DOCX
        "save_map": 5,               # Сохранение карты
        "boss_fight": 20,            # Босс-файт (100 квестов < 45 сек)
    }
    
    def __init__(self, save_file: str = "player_data.json"):
        """
        Инициализация системы геймификации.
        
        Args:
            save_file: путь к файлу с сохранением прогресса
        """
        self.save_file = save_file
        self.current_xp = 0
        self.current_level = "Ученик"
        self.achievements = []
        self.statistics = {
            "quests_created": 0,
            "exports_pdf": 0,
            "exports_docx": 0,
            "maps_saved": 0,
            "boss_defeated": False
        }
        
        # Загружаем прогресс если есть
        self.load_progress()
    
    def add_xp(self, amount_or_action: Union[str, int]) -> Tuple[int, bool, Optional[str]]:
        """
        Начисляет XP за действие или напрямую.
        
        Args:
            amount_or_action: либо название действия (str), либо количество XP (int)
        
        Returns:
            Кортеж: (количество XP, произошло ли повышение уровня, новый уровень)
        """
        # Определяем количество XP
        if isinstance(amount_or_action, str):
            # Это название действия
            if amount_or_action not in self.XP_REWARDS:
                print(f"⚠️ Неизвестное действие: {amount_or_action}")
                return (0, False, None)
            xp_earned = self.XP_REWARDS[amount_or_action]
            self._update_statistics(amount_or_action)
        else:
            # Это прямое количество XP
            xp_earned = amount_or_action
        
        old_level = self.current_level
        
        # Добавляем XP
        self.current_xp += xp_earned
        
        # Проверяем повышение уровня
        new_level = self._check_level_up()
        level_up = (new_level != old_level)
        
        if level_up:
            self.current_level = new_level
            print(f"🎉 ПОВЫШЕНИЕ УРОВНЯ! Теперь вы: {new_level}")
        
        # Сохраняем прогресс
        self.save_progress()
        
        return (xp_earned, level_up, new_level if level_up else None)
    
    def _check_level_up(self) -> str:
        """
        Проверяет текущий уровень игрока на основе XP.
        
        Returns:
            Название текущего уровня
        """
        current_level = "Ученик"
        
        for level, required_xp in sorted(self.LEVELS.items(), key=lambda x: x[1], reverse=True):
            if self.current_xp >= required_xp:
                current_level = level
                break
        
        return current_level
    
    def _update_statistics(self, action: str):
        """
        Обновляет статистику действий.
        
        Args:
            action: название действия
        """
        if action == "create_quest":
            self.statistics["quests_created"] += 1
        elif action == "export_pdf":
            self.statistics["exports_pdf"] += 1
        elif action == "export_docx":
            self.statistics["exports_docx"] += 1
        elif action == "save_map":
            self.statistics["maps_saved"] += 1
        elif action == "boss_fight":
            self.statistics["boss_defeated"] = True
    
    def get_progress(self) -> Dict:
        """
        Возвращает полную информацию о прогрессе.
        
        Returns:
            Словарь с XP, уровнем, прогрессом до следующего уровня
        """
        next_level_info = self._get_next_level_info()
        
        return {
            "current_xp": self.current_xp,
            "current_level": self.current_level,
            "next_level": next_level_info["name"],
            "xp_to_next_level": next_level_info["xp_needed"],
            "progress_percent": next_level_info["progress_percent"],
            "statistics": self.statistics
        }
    
    def get_level(self) -> str:
        """
        Возвращает текущий уровень игрока.
        
        Returns:
            Название текущего уровня
        """
        return self.current_level
    
    def get_xp(self) -> int:
        """
        Возвращает текущее количество XP.
        
        Returns:
            Количество XP
        """
        return self.current_xp
    
    def _get_next_level_info(self) -> Dict:
        """
        Получает информацию о следующем уровне.
        
        Returns:
            Словарь с данными о следующем уровне
        """
        # Сортируем уровни по возрастанию XP
        sorted_levels = sorted(self.LEVELS.items(), key=lambda x: x[1])
        
        # Находим следующий уровень
        next_level = None
        for level, required_xp in sorted_levels:
            if required_xp > self.current_xp:
                next_level = (level, required_xp)
                break
        
        if next_level is None:
            # Максимальный уровень достигнут
            return {
                "name": "МАКС",
                "xp_needed": 0,
                "progress_percent": 100
            }
        
        # Находим текущий уровень
        current_level_xp = self.LEVELS[self.current_level]
        next_level_xp = next_level[1]
        
        # Считаем прогресс
        xp_needed = next_level_xp - self.current_xp
        xp_range = next_level_xp - current_level_xp
        progress = ((self.current_xp - current_level_xp) / xp_range * 100) if xp_range > 0 else 0
        
        return {
            "name": next_level[0],
            "xp_needed": xp_needed,
            "progress_percent": round(progress, 1)
        }
    
    def save_progress(self):
        """Сохраняет прогресс в JSON файл"""
        data = {
            "current_xp": self.current_xp,
            "current_level": self.current_level,
            "achievements": self.achievements,
            "statistics": self.statistics,
            "last_save": datetime.now().isoformat()
        }
        
        try:
            with open(self.save_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"❌ Ошибка сохранения прогресса: {e}")
    
    def load_progress(self):
        """Загружает прогресс из JSON файла"""
        if not os.path.exists(self.save_file):
            return
        
        try:
            with open(self.save_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.current_xp = data.get("current_xp", 0)
            self.current_level = data.get("current_level", "Ученик")
            self.achievements = data.get("achievements", [])
            self.statistics = data.get("statistics", self.statistics)
            
            print(f"✅ Прогресс загружен: {self.current_level}, {self.current_xp} XP")
            
        except Exception as e:
            print(f"❌ Ошибка загрузки прогресса: {e}")
    
    def reset_progress(self):
        """Сбрасывает весь прогресс (для тестирования)"""
        self.current_xp = 0
        self.current_level = "Ученик"
        self.achievements = []
        self.statistics = {
            "quests_created": 0,
            "exports_pdf": 0,
            "exports_docx": 0,
            "maps_saved": 0,
            "boss_defeated": False
        }
        self.save_progress()
        print("🔄 Прогресс сброшен!")
    
    def get_level_description(self, level: str) -> str:
        """
        Возвращает описание уровня.
        
        Args:
            level: название уровня
        
        Returns:
            Описание уровня
        """
        descriptions = {
            "Ученик": "Новичок в мире магии документов. Только начинаете свой путь.",
            "Мастер нейромагии": "Опытный маг, умеющий создавать сложные заклинания.",
            "Архимаг документов": "Легендарный маг! Владеете всеми тайнами генерации квестов."
        }
        return descriptions.get(level, "Неизвестный уровень")


# Пример использования
if __name__ == "__main__":
    # Создаем систему геймификации
    game = GamificationSystem()
    
    print("=== QUEST MASTER - СИСТЕМА ГЕЙМИФИКАЦИИ ===\n")
    
    # Показываем начальный прогресс
    progress = game.get_progress()
    print(f"📊 Текущий уровень: {progress['current_level']}")
    print(f"⭐ XP: {progress['current_xp']}")
    print(f"🎯 До следующего уровня: {progress['xp_to_next_level']} XP\n")
    
    # Симулируем действия
    print("🎮 Создаем 5 квестов...")
    for i in range(5):
        xp, level_up, new_level = game.add_xp("create_quest")
        print(f"  ✅ Квест {i+1}: +{xp} XP")
        if level_up:
            print(f"     🎉 НОВЫЙ УРОВЕНЬ: {new_level}!")
    
    print("\n📄 Экспортируем в PDF...")
    game.add_xp("export_pdf")
    
    print("📄 Экспортируем в DOCX...")
    game.add_xp("export_docx")
    
    print("🗺️ Сохраняем карту...")
    game.add_xp("save_map")
    
    # Итоговый прогресс
    print("\n" + "="*50)
    progress = game.get_progress()
    print(f"📊 ИТОГОВЫЙ ПРОГРЕСС:")
    print(f"⭐ Уровень: {progress['current_level']}")
    print(f"💎 XP: {progress['current_xp']}")
    print(f"📈 Прогресс до {progress['next_level']}: {progress['progress_percent']}%")
    print(f"\n📊 СТАТИСТИКА:")
    print(f"   Квестов создано: {progress['statistics']['quests_created']}")
    print(f"   PDF экспортов: {progress['statistics']['exports_pdf']}")
    print(f"   DOCX экспортов: {progress['statistics']['exports_docx']}")
    print(f"   Карт сохранено: {progress['statistics']['maps_saved']}")
    
    print("\n💾 Прогресс автоматически сохранен в player_data.json")