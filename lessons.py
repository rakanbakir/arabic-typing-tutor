#!/usr/bin/env python3
"""
Arabic Typing Tutor - Lesson Manager Module
"""

import json
import os
from logging_system import get_logger, log_performance

logger = get_logger('lessons')

class LessonManager:
    """Manages lessons for the Arabic typing tutor."""

    def __init__(self, lessons_file='lessons.json'):
        """Initialize the lesson manager."""
        self.lessons_file = lessons_file
        self.lessons = {}
        self.load_lessons()

    @log_performance
    def load_lessons(self):
        """Load lessons from the JSON file."""
        try:
            if os.path.exists(self.lessons_file):
                with open(self.lessons_file, 'r', encoding='utf-8') as f:
                    self.lessons = json.load(f)
                logger.info(f"Loaded {len(self.lessons)} lessons from file")
            else:
                logger.warning(f"Lessons file {self.lessons_file} not found, creating default lessons")
                self.create_default_lessons()
                self.save_lessons()
        except Exception as e:
            logger.error(f"Error loading lessons: {e}")
            self.create_default_lessons()

    def create_default_lessons(self):
        """Create default lessons if none exist."""
        self.lessons = {
            "lesson_1": {
                "name": "Basic Arabic Letters",
                "description": "Learn the basic Arabic letters",
                "text": "ا ب ت ث ج ح خ د ذ ر ز س ش ص ض ط ظ ع غ ف ق ك ل م ن ه و ي"
            },
            "lesson_2": {
                "name": "Simple Words",
                "description": "Practice simple Arabic words",
                "text": "مرحبا كيف حالك اسمي أحمد أدرس اللغة العربية"
            },
            "lesson_3": {
                "name": "Arabic Numbers",
                "description": "Practice Arabic numerals",
                "text": "١ ٢ ٣ ٤ ٥ ٦ ٧ ٨ ٩ ٠"
            },
            "lesson_4": {
                "name": "Common Phrases",
                "description": "Learn common Arabic phrases",
                "text": "السلام عليكم كيف حالك شكرا لك مع السلامة"
            },
            "lesson_5": {
                "name": "Arabic Diacritics",
                "description": "Practice Arabic letters with diacritics",
                "text": "بِسْمِ اللَّهِ الرَّحْمَنِ الرَّحِيمِ"
            },
            "lesson_6": {
                "name": "Advanced Text",
                "description": "Practice with longer Arabic text",
                "text": "العلم نور والجهل ظلام والصبر مفتاح الفرج والعمل عبادة"
            }
        }
        logger.info("Created default lessons")

    @log_performance
    def save_lessons(self):
        """Save lessons to the JSON file."""
        try:
            with open(self.lessons_file, 'w', encoding='utf-8') as f:
                json.dump(self.lessons, f, ensure_ascii=False, indent=2)
            logger.info(f"Saved {len(self.lessons)} lessons to file")
        except Exception as e:
            logger.error(f"Error saving lessons: {e}")

    def get_lesson(self, lesson_name):
        """Get a specific lesson by name."""
        return self.lessons.get(lesson_name)

    def get_lesson_names(self):
        """Get a list of all lesson names."""
        return list(self.lessons.keys())

    def get_all_lessons(self):
        """Get all lessons."""
        return self.lessons

    def add_lesson(self, name, lesson_data):
        """Add a new lesson."""
        self.lessons[name] = lesson_data
        self.save_lessons()
        logger.info(f"Added new lesson: {name}")

    def update_lesson(self, name, lesson_data):
        """Update an existing lesson."""
        if name in self.lessons:
            self.lessons[name] = lesson_data
            self.save_lessons()
            logger.info(f"Updated lesson: {name}")
        else:
            logger.warning(f"Lesson {name} not found for update")

    def delete_lesson(self, name):
        """Delete a lesson."""
        if name in self.lessons:
            del self.lessons[name]
            self.save_lessons()
            logger.info(f"Deleted lesson: {name}")
        else:
            logger.warning(f"Lesson {name} not found for deletion")