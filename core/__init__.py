"""
Core модуль квест-генератора.
Содержит основные компоненты системы.
"""

from .database import Database
from .template_engine import TemplateEngine
from .gamification import GamificationSystem

__all__ = ['Database', 'TemplateEngine', 'GamificationSystem']
__version__ = '1.0.0'