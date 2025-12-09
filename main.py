import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont
from main_window import MainWindow


def main():
    """Точка входа в приложение"""
    # Создаем приложение Qt
    app = QApplication(sys.argv)
    
    # Устанавливаем глобальный шрифт
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    # Устанавливаем название приложения
    app.setApplicationName("Квест-Мастер")
    app.setOrganizationName("Quest Master Studio")
    
    # Создаем и показываем главное окно
    window = MainWindow()
    window.show()
    
    # Запускаем event loop
    sys.exit(app.exec())


if __name__ == "__main__":
    print("=" * 60)
    print("🎮 КВЕСТ-МАСТЕР: ГЕНЕРАТОР ПРИКЛЮЧЕНИЙ")
    print("=" * 60)
    print("📚 Версия: 1.0.0")
    print("👨‍💻 Разработчик: Quest Master Studio")
    print("=" * 60)
    print("\n✨ Запуск приложения...\n")
    
    main()