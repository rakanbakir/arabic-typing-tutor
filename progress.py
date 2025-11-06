#!/usr/bin/env python3

"""
Arabic Typing Tutor - Progress Tracking Module
"""

import sqlite3
import os
from datetime import datetime, date
from typing import List, Dict, Tuple
from logging_system import get_logger, performance_timer

progress_logger = get_logger('progress')

class ProgressTracker:
    """Tracks and stores user progress in the Arabic typing tutor."""

    def __init__(self, db_file="progress.db"):
        self.db_file = db_file
        self.connection = None
        progress_logger.info(f"Initializing progress tracker with database: {db_file}")
        self.init_database()

    def init_database(self):
        """Initialize the SQLite database and create tables."""
        progress_logger.debug("Initializing database schema")

        try:
            self.connection = sqlite3.connect(self.db_file)
            cursor = self.connection.cursor()

            # Create progress table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS progress (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    lesson_name TEXT NOT NULL,
                    wpm INTEGER NOT NULL,
                    accuracy REAL NOT NULL,
                    errors INTEGER NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Create achievements table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS achievements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT,
                    unlocked_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(name)
                )
            ''')

            self.connection.commit()
            progress_logger.info("Database initialized successfully")

        except Exception as e:
            progress_logger.error(f"Failed to initialize database: {e}")
            if self.connection:
                self.connection.close()
            raise

    def _get_cursor(self):
        """Get a database cursor, ensuring connection is valid."""
        if not self.connection:
            self.init_database()
        return self.connection.cursor()

    def _close_cursor(self, cursor):
        """Close a cursor (no-op for persistent connection)."""
        cursor.close()

    def save_progress(self, lesson_name: str, wpm: int, accuracy: float, errors: int):
        """Save a progress entry."""
        progress_logger.debug(f"Saving progress for lesson '{lesson_name}': WPM={wpm}, Accuracy={accuracy:.1f}%, Errors={errors}")

        try:
            with performance_timer("progress_save_db"):
                cursor = self._get_cursor()
                cursor.execute('''
                    INSERT INTO progress (lesson_name, wpm, accuracy, errors)
                    VALUES (?, ?, ?, ?)
                ''', (lesson_name, wpm, accuracy, errors))
                self.connection.commit()
                self._close_cursor(cursor)

            progress_logger.info(f"Progress saved successfully for lesson '{lesson_name}'")

            # Check for achievements
            self.check_achievements(lesson_name, wpm, accuracy)

        except Exception as e:
            progress_logger.error(f"Failed to save progress for lesson '{lesson_name}': {e}")
            raise

    def get_progress_history(self, lesson_name: str = None, limit: int = 50) -> List[Tuple]:
        """Get progress history, optionally filtered by lesson."""
        progress_logger.debug(f"Retrieving progress history{' for lesson ' + lesson_name if lesson_name else ''} (limit: {limit})")

        try:
            with performance_timer("progress_history_query"):
                cursor = self._get_cursor()

                if lesson_name:
                    cursor.execute('''
                        SELECT lesson_name, wpm, accuracy, errors, timestamp
                        FROM progress
                        WHERE lesson_name = ?
                        ORDER BY timestamp DESC
                        LIMIT ?
                    ''', (lesson_name, limit))
                else:
                    cursor.execute('''
                        SELECT lesson_name, wpm, accuracy, errors, timestamp
                        FROM progress
                        ORDER BY timestamp DESC
                        LIMIT ?
                    ''', (limit,))

                results = cursor.fetchall()
                self._close_cursor(cursor)

            progress_logger.debug(f"Retrieved {len(results)} progress records")
            return results

        except Exception as e:
            progress_logger.error(f"Failed to retrieve progress history: {e}")
            return []

    def get_average_stats(self, lesson_name: str = None) -> Dict:
        """Get average statistics, optionally for a specific lesson."""
        progress_logger.debug(f"Calculating average stats{' for lesson ' + lesson_name if lesson_name else ''}")

        try:
            with performance_timer("average_stats_query"):
                cursor = self._get_cursor()

                if lesson_name:
                    cursor.execute('''
                        SELECT AVG(wpm), AVG(accuracy), AVG(errors), COUNT(*)
                        FROM progress
                        WHERE lesson_name = ?
                    ''', (lesson_name,))
                else:
                    cursor.execute('''
                        SELECT AVG(wpm), AVG(accuracy), AVG(errors), COUNT(*)
                        FROM progress
                    ''')

                result = cursor.fetchone()
                self._close_cursor(cursor)

            if result and result[3] > 0:
                stats = {
                    'avg_wpm': round(result[0], 1),
                    'avg_accuracy': round(result[1], 1),
                    'avg_errors': round(result[2], 1),
                    'total_sessions': result[3]
                }
                progress_logger.debug(f"Average stats calculated: {stats}")
                return stats
            else:
                progress_logger.debug("No progress data available")
                return {'avg_wpm': 0, 'avg_accuracy': 0, 'avg_errors': 0, 'total_sessions': 0}

        except Exception as e:
            progress_logger.error(f"Failed to calculate average stats: {e}")
            return {'avg_wpm': 0, 'avg_accuracy': 0, 'avg_errors': 0, 'total_sessions': 0}

    def get_daily_progress(self, days: int = 7) -> List[Dict]:
        """Get daily progress summary for the last N days."""
        progress_logger.debug(f"Retrieving daily progress for last {days} days")

        try:
            with performance_timer("daily_progress_query"):
                cursor = self._get_cursor()
                cursor.execute('''
                    SELECT DATE(timestamp), AVG(wpm), AVG(accuracy), COUNT(*)
                    FROM progress
                    WHERE timestamp >= date('now', '-{} days')
                    GROUP BY DATE(timestamp)
                    ORDER BY DATE(timestamp) DESC
                '''.format(days))

                results = cursor.fetchall()
                self._close_cursor(cursor)

            daily_stats = []
            for row in results:
                daily_stats.append({
                    'date': row[0],
                    'avg_wpm': round(row[1], 1),
                    'avg_accuracy': round(row[2], 1),
                    'sessions': row[3]
                })

            progress_logger.debug(f"Retrieved {len(daily_stats)} daily progress records")
            return daily_stats

        except Exception as e:
            progress_logger.error(f"Failed to retrieve daily progress: {e}")
            return []

    def check_achievements(self, lesson_name: str, wpm: int, accuracy: float):
        """Check and unlock achievements based on performance."""
        progress_logger.debug(f"Checking achievements for lesson '{lesson_name}' (WPM: {wpm}, Accuracy: {accuracy:.1f}%)")

        try:
            cursor = self._get_cursor()
            achievements = []

            # First lesson completed
            cursor.execute("SELECT COUNT(*) FROM progress")
            total_sessions = cursor.fetchone()[0]
            if total_sessions == 1:
                achievements.append(("First Steps", "Completed your first typing lesson"))

            # High accuracy
            if accuracy >= 95:
                achievements.append(("Perfectionist", "Achieved 95% or higher accuracy"))

            # Fast typer
            if wpm >= 50:
                achievements.append(("Speed Demon", "Reached 50 WPM or faster"))

            # Consistent learner
            cursor.execute("SELECT COUNT(*) FROM progress WHERE DATE(timestamp) = DATE('now')")
            today_sessions = cursor.fetchone()[0]
            if today_sessions >= 5:
                achievements.append(("Dedicated Learner", "Completed 5 or more lessons today"))

            # Insert new achievements
            for name, desc in achievements:
                try:
                    cursor.execute('''
                        INSERT OR IGNORE INTO achievements (name, description)
                        VALUES (?, ?)
                    ''', (name, desc))
                    progress_logger.info(f"Achievement unlocked: {name}")
                except sqlite3.IntegrityError:
                    pass  # Achievement already exists

            self.connection.commit()
            self._close_cursor(cursor)

        except Exception as e:
            progress_logger.error(f"Failed to check achievements: {e}")

    def get_achievements(self) -> List[Tuple]:
        """Get all unlocked achievements."""
        progress_logger.debug("Retrieving achievements")

        try:
            cursor = self._get_cursor()

            cursor.execute('''
                SELECT name, description, unlocked_date
                FROM achievements
                ORDER BY unlocked_date DESC
            ''')

            results = cursor.fetchall()
            self._close_cursor(cursor)

            progress_logger.debug(f"Retrieved {len(results)} achievements")
            return results

        except Exception as e:
            progress_logger.error(f"Failed to retrieve achievements: {e}")
            return []

    def export_progress(self, filename: str):
        """Export progress data to a CSV file."""
        progress_logger.info(f"Exporting progress data to {filename}")

        try:
            import csv

            progress_data = self.get_progress_history(limit=1000)

            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['Lesson', 'WPM', 'Accuracy', 'Errors', 'Timestamp'])
                writer.writerows(progress_data)

            progress_logger.info(f"Progress data exported successfully to {filename}")

        except Exception as e:
            progress_logger.error(f"Failed to export progress data: {e}")
            raise

    def close(self):
        """Close the database connection."""
        if self.connection:
            progress_logger.info("Closing database connection")
            self.connection.close()
            self.connection = None