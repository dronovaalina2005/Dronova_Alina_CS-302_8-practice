import os
from jinja2 import Environment, FileSystemLoader
from datetime import datetime
from typing import Dict

class TemplateEngine:
    """
    Движок для генерации документов из шаблонов Jinja2.
    Поддерживает экспорт в HTML, PDF и DOCX.
    """
    
    def __init__(self, templates_dir: str = "templates") -> None:
        """
        Инициализация движка шаблонов.
        
        Args:
            templates_dir: путь к папке с шаблонами
        """
        self.templates_dir = templates_dir
        
        # Создаем папку если её нет
        if not os.path.exists(templates_dir):
            os.makedirs(templates_dir)
            print(f"✅ Создана папка {templates_dir}/")
        
        # Настраиваем Jinja2
        self.env = Environment(
            loader=FileSystemLoader(templates_dir),
            autoescape=True
        )
        
        # Создаем базовые шаблоны если их нет
        self._create_default_templates()
    
    def _create_default_templates(self) -> None:
        """Создает стандартные шаблоны если их нет"""
        templates = {
            "royal_decree.html": self._get_royal_decree_template(),
            "guild_contract.html": self._get_guild_contract_template(),
            "ancient_scroll.html": self._get_ancient_scroll_template()
        }
        
        for filename, content in templates.items():
            filepath = os.path.join(self.templates_dir, filename)
            if not os.path.exists(filepath):
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"✅ Создан шаблон: {filename}")
    
    def _get_royal_decree_template(self) -> str:
        """Шаблон: Королевский указ (официальный стиль)"""
        return """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Uncial+Antiqua&display=swap');
        
        body {
            font-family: 'Uncial Antiqua', cursive;
            background: linear-gradient(to bottom, #f4e4c1, #e8d4a8);
            padding: 50px;
            margin: 0;
        }
        .decree {
            max-width: 600px;
            margin: 0 auto;
            background: white;
            padding: 40px;
            border: 5px solid #8b4513;
            box-shadow: 0 0 20px rgba(0,0,0,0.3);
        }
        h1 {
            text-align: center;
            color: #8b0000;
            font-size: 32px;
            margin-bottom: 30px;
            border-bottom: 3px solid #8b4513;
            padding-bottom: 10px;
        }
        .seal {
            text-align: center;
            font-size: 48px;
            margin: 20px 0;
        }
        .field {
            margin: 15px 0;
            padding: 10px;
            background: #fef9e7;
            border-left: 4px solid #8b4513;
        }
        .label {
            font-weight: bold;
            color: #8b4513;
        }
        .signature {
            text-align: right;
            margin-top: 40px;
            font-style: italic;
        }
    </style>
</head>
<body>
    <div class="decree">
        <div class="seal">👑</div>
        <h1>Королевский Указ</h1>
        
        <div class="field">
            <span class="label">Название:</span> {{ title }}
        </div>
        
        <div class="field">
            <span class="label">Сложность:</span> {{ difficulty }}
        </div>
        
        <div class="field">
            <span class="label">Награда:</span> {{ reward }} золотых
        </div>
        
        <div class="field">
            <span class="label">Описание:</span><br>
            {{ description }}
        </div>
        
        {% if deadline %}
        <div class="field">
            <span class="label">Срок выполнения:</span> {{ deadline }}
        </div>
        {% endif %}
        
        <div class="signature">
            Издано: {{ created_at }}<br>
            Его Величество, Король Приключений
        </div>
    </div>
</body>
</html>"""
    
    def _get_guild_contract_template(self) -> str:
        """Шаблон: Гильдейский контракт (деловой стиль)"""
        return """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Uncial+Antiqua&display=swap');
        
        body {
            font-family: 'Uncial Antiqua', cursive;
            background: #2c3e50;
            padding: 30px;
        }
        .contract {
            max-width: 650px;
            margin: 0 auto;
            background: #ecf0f1;
            padding: 40px;
            border: 2px solid #34495e;
            box-shadow: 0 5px 15px rgba(0,0,0,0.5);
        }
        h1 {
            text-align: center;
            color: #2c3e50;
            border-bottom: 2px solid #34495e;
            padding-bottom: 15px;
        }
        .header {
            text-align: center;
            margin-bottom: 30px;
            font-size: 36px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }
        td {
            padding: 12px;
            border: 1px solid #bdc3c7;
        }
        .label-cell {
            background: #34495e;
            color: white;
            font-weight: bold;
            width: 35%;
        }
        .value-cell {
            background: white;
        }
        .footer {
            margin-top: 30px;
            text-align: center;
            font-size: 14px;
            color: #7f8c8d;
        }
    </style>
</head>
<body>
    <div class="contract">
        <div class="header">⚔️</div>
        <h1>Гильдейский Контракт</h1>
        
        <table>
            <tr>
                <td class="label-cell">Название квеста:</td>
                <td class="value-cell">{{ title }}</td>
            </tr>
            <tr>
                <td class="label-cell">Уровень сложности:</td>
                <td class="value-cell">{{ difficulty }}</td>
            </tr>
            <tr>
                <td class="label-cell">Вознаграждение:</td>
                <td class="value-cell">{{ reward }} золотых монет</td>
            </tr>
            <tr>
                <td class="label-cell">Детали задания:</td>
                <td class="value-cell">{{ description }}</td>
            </tr>
            {% if deadline %}
            <tr>
                <td class="label-cell">Дедлайн:</td>
                <td class="value-cell">{{ deadline }}</td>
            </tr>
            {% endif %}
        </table>
        
        <div class="footer">
            Контракт выдан: {{ created_at }}<br>
            Гильдия Приключенцев<br>
            "Во славу героев!"
        </div>
    </div>
</body>
</html>"""
    
    def _get_ancient_scroll_template(self) -> str:
        """Шаблон: Древний свиток (загадочный стиль)"""
        return """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Uncial+Antiqua&display=swap');
        
        body {
            font-family: 'Uncial Antiqua', cursive;
            background: #1a1a1a;
            padding: 40px;
        }
        .scroll {
            max-width: 600px;
            margin: 0 auto;
            background: linear-gradient(to bottom, #3d2817, #2a1810);
            padding: 50px;
            border-radius: 10px;
            box-shadow: 0 0 30px rgba(255, 215, 0, 0.3);
            color: #d4af37;
        }
        h1 {
            text-align: center;
            font-size: 36px;
            color: #ffd700;
            text-shadow: 0 0 10px #ffd700;
            margin-bottom: 30px;
        }
        .mystical-symbol {
            text-align: center;
            font-size: 48px;
            margin: 20px 0;
            animation: glow 2s ease-in-out infinite;
        }
        @keyframes glow {
            0%, 100% { opacity: 0.7; }
            50% { opacity: 1; text-shadow: 0 0 20px #ffd700; }
        }
        .section {
            margin: 20px 0;
            padding: 15px;
            background: rgba(255, 215, 0, 0.1);
            border: 1px solid #d4af37;
            border-radius: 5px;
        }
        .rune {
            display: inline-block;
            color: #ffd700;
            font-weight: bold;
            margin-right: 10px;
        }
        .prophecy {
            text-align: center;
            margin-top: 40px;
            font-style: italic;
            color: #b8860b;
        }
    </style>
</head>
<body>
    <div class="scroll">
        <div class="mystical-symbol">🔮</div>
        <h1>Древний Свиток</h1>
        
        <div class="section">
            <span class="rune">◈</span>
            <strong>Пророчество:</strong> {{ title }}
        </div>
        
        <div class="section">
            <span class="rune">◈</span>
            <strong>Испытание:</strong> {{ difficulty }}
        </div>
        
        <div class="section">
            <span class="rune">◈</span>
            <strong>Дары судьбы:</strong> {{ reward }} золота
        </div>
        
        <div class="section">
            <span class="rune">◈</span>
            <strong>Знаки на песке времени:</strong><br><br>
            {{ description }}
        </div>
        
        {% if deadline %}
        <div class="section">
            <span class="rune">◈</span>
            <strong>Когда звёзды сойдутся:</strong> {{ deadline }}
        </div>
        {% endif %}
        
        <div class="prophecy">
            Записано в летописи: {{ created_at }}<br>
            Хранитель Древних Тайн
        </div>
    </div>
</body>
</html>"""
    
    def render_to_html(self, template_name: str, quest_data: Dict) -> str:
        """
        Рендерит шаблон в HTML.
        
        Args:
            template_name: имя шаблона (royal_decree, guild_contract, ancient_scroll)
            quest_data: данные квеста
        
        Returns:
            HTML код
        """
        # Добавляем текущую дату если её нет
        if 'created_at' not in quest_data:
            quest_data['created_at'] = datetime.now().strftime("%d.%m.%Y %H:%M")
        
        # Загружаем шаблон
        template_file = f"{template_name}.html"
        template = self.env.get_template(template_file)
        
        # Рендерим
        html = template.render(**quest_data)
        return html
    
    def export_to_html(self, template_name: str, quest_data: Dict, 
                       output_file: str) -> bool:
        """
        Экспортирует в HTML файл.
        
        Args:
            template_name: имя шаблона
            quest_data: данные квеста
            output_file: путь для сохранения
        
        Returns:
            True если успешно
        """
        try:
            html = self.render_to_html(template_name, quest_data)
            
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html)
            
            print(f"✅ HTML сохранен: {output_file}")
            return True
            
        except Exception as e:
            print(f"❌ Ошибка экспорта HTML: {e}")
            return False
    
    def export_to_pdf(self, template_name: str, quest_data: Dict, 
                      output_file: str) -> bool:
        """
        Экспортирует в PDF через weasyprint.
        
        Args:
            template_name: имя шаблона
            quest_data: данные квеста
            output_file: путь для сохранения
        
        Returns:
            True если успешно
        """
        try:
            from weasyprint import HTML
            
            html = self.render_to_html(template_name, quest_data)
            HTML(string=html).write_pdf(output_file)
            
            print(f"✅ PDF сохранен: {output_file}")
            return True
            
        except ImportError:
            print("❌ weasyprint не установлен! Установите: pip install weasyprint")
            return False
        except Exception as e:
            print(f"❌ Ошибка экспорта PDF: {e}")
            return False
    
    def export_to_docx(self, quest_data: Dict, output_file: str) -> bool:
        """
        Экспортирует в DOCX через python-docx.
        
        Args:
            quest_data: данные квеста
            output_file: путь для сохранения
        
        Returns:
            True если успешно
        """
        try:
            from docx import Document
            from docx.enum.text import WD_ALIGN_PARAGRAPH
            
            doc = Document()
            
            # Заголовок
            title = doc.add_heading(quest_data.get('title', 'Квест'), 0)
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # Сложность
            p = doc.add_paragraph()
            p.add_run('Сложность: ').bold = True
            p.add_run(quest_data.get('difficulty', 'Не указана'))
            
            # Награда
            p = doc.add_paragraph()
            p.add_run('Награда: ').bold = True
            p.add_run(f"{quest_data.get('reward', 0)} золотых")
            
            # Описание
            p = doc.add_paragraph()
            p.add_run('Описание:').bold = True
            doc.add_paragraph(quest_data.get('description', 'Нет описания'))
            
            # Дедлайн (если есть)
            if 'deadline' in quest_data and quest_data['deadline']:
                p = doc.add_paragraph()
                p.add_run('Срок выполнения: ').bold = True
                p.add_run(quest_data['deadline'])
            
            # Дата создания
            doc.add_paragraph()
            p = doc.add_paragraph(f"Создано: {quest_data.get('created_at', 'неизвестно')}")
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            
            # Сохранение
            doc.save(output_file)
            
            print(f"✅ DOCX сохранен: {output_file}")
            return True
            
        except ImportError:
            print("❌ python-docx не установлен! Установите: pip install python-docx")
            return False
        except Exception as e:
            print(f"❌ Ошибка экспорта DOCX: {e}")
            return False


# Пример использования
if __name__ == "__main__":
    # Создаем движок
    engine = TemplateEngine()
    
    # Тестовые данные квеста
    quest = {
        "title": "Спасти принцессу из башни",
        "difficulty": "Эпический",
        "reward": 5000,
        "description": "Злой дракон похитил принцессу и заточил её в высокой башне. Необходимо победить дракона и освободить пленницу.",
        "deadline": "31.12.2025 23:59"
    }
    
    print("=== ТЕСТ TEMPLATE ENGINE ===\n")
    
    # Экспорт в HTML
    print("1️⃣ Экспорт в HTML...")
    engine.export_to_html("royal_decree", quest, "quest_royal.html")
    engine.export_to_html("guild_contract", quest, "quest_guild.html")
    engine.export_to_html("ancient_scroll", quest, "quest_scroll.html")
    
    # Экспорт в DOCX
    print("\n2️⃣ Экспорт в DOCX...")
    engine.export_to_docx(quest, "quest.docx")
    
    # Экспорт в PDF (опционально, требует weasyprint)
    print("\n3️⃣ Экспорт в PDF...")
    engine.export_to_pdf("royal_decree", quest, "quest_royal.pdf")
    
    print("\n✅ Все тесты выполнены!")