#!/usr/bin/env python3
"""
Arabic Typing Tutor - GUI Module
"""

import tkinter as tk
from tkinter import ttk, messagebox
import time
import random
from lessons import LessonManager
from progress import ProgressTracker
from audio import AudioFeedback
from logging_system import logger, get_logger, performance_timer
import matplotlib.dates as mdates

# Get logger for GUI module
gui_logger = get_logger('gui')

class AnimatedProgressBar(ttk.Frame):
    """Animated progress bar with smooth transitions."""
    
    def __init__(self, parent, display_mode="percentage", **kwargs):
        super().__init__(parent, **kwargs)
        self.current_value = 0
        self.target_value = 0
        self.max_value = 100
        self.display_mode = display_mode  # "percentage" or "wpm"
        
        # Create canvas for custom progress bar
        self.canvas = tk.Canvas(self, height=20, bg='#f0f0f0', highlightthickness=0)
        self.canvas.pack(fill=tk.X, expand=True)
        
        # Draw initial progress bar
        self.draw_progress_bar()
        
    def set_value(self, value, animate=True):
        """Set progress bar value with optional animation."""
        if self.display_mode == "wpm":
            # For WPM, allow higher values and scale the progress bar
            self.target_value = max(0, value)
            # Scale the progress bar (cap visual progress at 100 for display)
            visual_value = min(value, 100)
        else:
            self.target_value = max(0, min(self.max_value, value))
            visual_value = self.target_value
        
        if animate:
            self.animate_to_target()
        else:
            self.current_value = visual_value
            self.draw_progress_bar()
    
    def animate_to_target(self):
        """Animate progress bar to target value with optimized timing."""
        if self.display_mode == "wpm":
            # For WPM, animate the visual progress bar but show actual WPM value
            visual_target = min(self.target_value, 100)
            if abs(self.current_value - visual_target) < 1:
                self.current_value = visual_target
                self.draw_progress_bar()
                return
        else:
            if abs(self.current_value - self.target_value) < 1:
                self.current_value = self.target_value
                self.draw_progress_bar()
                return
            
        # Smooth animation with reduced frequency (30 FPS instead of 60)
        if self.display_mode == "wpm":
            visual_target = min(self.target_value, 100)
            step = (visual_target - self.current_value) * 0.15  # Slower animation
        else:
            step = (self.target_value - self.current_value) * 0.15  # Slower animation
        self.current_value += step
        
        self.draw_progress_bar()
        self.after(33, self.animate_to_target)  # ~30 FPS instead of 60
    
    def draw_progress_bar(self):
        """Draw the progress bar on canvas."""
        self.canvas.delete('progress')
        
        width = self.canvas.winfo_width()
        if width <= 1:
            width = 200  # Default width
            
        # Background
        self.canvas.create_rectangle(0, 0, width, 20, fill='#e0e0e0', tags='progress')
        
        # Progress fill
        progress_width = (self.current_value / self.max_value) * width
        if progress_width > 0:
            # Gradient effect
            for i in range(int(progress_width)):
                ratio = i / width
                green = int(255 * ratio)
                red = int(255 * (1 - ratio))
                color = f'#{red:02x}{green:02x}00'
                self.canvas.create_line(i, 0, i, 20, fill=color, tags='progress')
            
            # Border
            self.canvas.create_rectangle(0, 0, progress_width, 20, outline='#4CAF50', width=1, tags='progress')
        
        # Text
        if self.display_mode == "wpm":
            text = f"{int(self.current_value)} WPM"
        else:
            text = f"{self.current_value:.1f}%"
        self.canvas.create_text(width//2, 10, text=text, fill='black', font=('Arial', 8, 'bold'), tags='progress')

class KeyboardWidget(ttk.Frame):
    """Visual keyboard widget that shows Arabic letters and highlights pressed keys."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.key_to_button = {}
        self.button_positions = []
        self.current_highlighted = None
        self.particles = []
        self.shift_pressed = False
        
        # Define layouts - Direct Arabic characters based on standard QWERTY mapping
        self.normal_layout = [
            ['ذ', '١', '٢', '٣', '٤', '٥', '٦', '٧', '٨', '٩', '٠', '-', '='],
            ['ض', 'ص', 'ث', 'ق', 'ف', 'غ', 'ع', 'ه', 'خ', 'ح', 'ج', 'د', '\\'],
            ['ش', 'س', 'ي', 'ب', 'ل', 'ا', 'ت', 'ن', 'م', 'ك', 'ط'],
            ['ئ', 'ء', 'ؤ', 'ر', 'لا', 'ى', 'ة', 'و', 'ز', 'ظ']
        ]
        
        # No separate Arabic mapping needed since we show Arabic directly
        self.arabic_mapping = {}
        
        self.shift_layout = [
            ['ّ', '!', '@', '#', '$', '%', '^', '&', '*', '(', ')', '_', '+'],
            ['َ', 'ً', 'ُ', 'ٌ', 'لإ', 'إ', "'", '÷', '×', '؛', '<', '>', '|'],
            ['ِ', 'ٍ', ']', '[', 'لأ', 'أ', 'ـ', '،', '/', ':', '"'],
            ['~', 'ْ', '{', '}', 'لآ', 'آ', "'", ',', '.', '؟']
        ]
        
        self.setup_keyboard()
        self.animate_particles()

    def setup_keyboard(self):
        """Set up the keyboard layout."""
        layout = self.normal_layout
        
        # Create canvas for particles
        self.particle_canvas = tk.Canvas(self, width=800, height=120, bg='white', highlightthickness=0)
        self.particle_canvas.pack(side=tk.TOP, pady=(0, 5))
        
        for row_idx, row in enumerate(layout):
            row_buttons = []
            row_frame = ttk.Frame(self)
            row_frame.pack(pady=1)
            
            for key in row:
                # Create button with enhanced styling - show English letter
                btn = tk.Button(row_frame, text=key, width=4, height=1,
                               font=("Arial", 12, "bold"), relief=tk.RAISED,
                               bg='#f0f0f0', fg='black', activebackground='#e0e0e0',
                               borderwidth=2, highlightthickness=0)
                btn.pack(side=tk.LEFT, padx=1)
                row_buttons.append(btn)
                # Map both English key and its Arabic equivalent
                self.key_to_button[key] = btn
                if key in self.arabic_mapping:
                    self.key_to_button[self.arabic_mapping[key]] = btn
            
            self.button_positions.append(row_buttons)

        # Space bar
        space_buttons = []
        space_frame = ttk.Frame(self)
        space_frame.pack(pady=3)
        space_btn = tk.Button(space_frame, text='Space', width=40, height=1,
                             font=("Arial", 12, "bold"), relief=tk.RAISED,
                             bg='#f0f0f0', fg='black', activebackground='#e0e0e0',
                             borderwidth=2, highlightthickness=0)
        space_btn.pack()
        space_buttons.append(space_btn)
        self.button_positions.append(space_buttons)
        self.key_to_button[' '] = space_btn

    def update_display(self, shift):
        """Update keyboard display for shift state."""
        layout = self.shift_layout if shift else self.normal_layout
        
        for row_idx, row in enumerate(layout):
            if row_idx < len(self.button_positions):
                for col_idx, key in enumerate(row):
                    if col_idx < len(self.button_positions[row_idx]):
                        btn = self.button_positions[row_idx][col_idx]
                        old_text = btn.cget('text')
                        btn.config(text=key)
                        # Update key_to_button mapping for both English and Arabic
                        if old_text in self.key_to_button:
                            del self.key_to_button[old_text]
                        self.key_to_button[key] = btn
                        # Also map Arabic equivalent if it exists
                        if key in self.arabic_mapping:
                            self.key_to_button[self.arabic_mapping[key]] = btn
        
        # Space remains the same
        if len(self.button_positions) > 4:
            space_btn = self.button_positions[4][0]
            space_btn.config(text='Space')
            self.key_to_button[' '] = space_btn

    def highlight_key(self, key):
        """Highlight the specified key with smooth animation."""
        # Clear previous highlight
        if self.current_highlighted and self.current_highlighted in self.key_to_button:
            self.animate_color_change(self.key_to_button[self.current_highlighted], '#f0f0f0')

        # Highlight new key with animation
        if key in self.key_to_button:
            btn = self.key_to_button[key]
            self.animate_color_change(btn, '#ffff99')  # Light yellow
            self.current_highlighted = key
            
            # Create particle effect for correct typing
            if hasattr(self, 'create_particles'):
                self.create_particles(btn)
            
            # Auto-clear highlight after a short time
            self.after(300, lambda: self.clear_highlight(key))

    def animate_color_change(self, button, target_color, steps=10):
        """Smoothly animate button color change."""
        current_color = button.cget('bg')
        
        # Convert colors to RGB
        current_rgb = self.hex_to_rgb(current_color)
        target_rgb = self.hex_to_rgb(target_color)
        
        if current_rgb and target_rgb:
            for step in range(steps + 1):
                ratio = step / steps
                r = int(current_rgb[0] + (target_rgb[0] - current_rgb[0]) * ratio)
                g = int(current_rgb[1] + (target_rgb[1] - current_rgb[1]) * ratio)
                b = int(current_rgb[2] + (target_rgb[2] - current_rgb[2]) * ratio)
                
                color = f'#{r:02x}{g:02x}{b:02x}'
                
                def update_color(btn=button, col=color):
                    btn.config(bg=col)
                
                self.after(step * 20, update_color)

    def hex_to_rgb(self, hex_color):
        """Convert hex color to RGB tuple."""
        try:
            hex_color = hex_color.lstrip('#')
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        except:
            return None

    def create_particles(self, button):
        """Create particle effect around a button."""
        # Get button position relative to canvas
        try:
            x = button.winfo_x() + button.winfo_width() // 2
            y = button.winfo_y() + button.winfo_height() // 2
            
            # Adjust for canvas position
            canvas_x = self.particle_canvas.winfo_x()
            canvas_y = self.particle_canvas.winfo_y()
            x = x - canvas_x + 50  # Offset for better positioning
            y = y - canvas_y + 50
            
            # Create 5-8 particles
            for _ in range(random.randint(5, 8)):
                particle = {
                    'x': x,
                    'y': y,
                    'vx': random.uniform(-2, 2),
                    'vy': random.uniform(-3, -1),
                    'life': 30,
                    'color': random.choice(['#FFD700', '#FFA500', '#FF6347', '#32CD32'])
                }
                self.particles.append(particle)
        except:
            pass  # Skip particle creation if positioning fails

    def animate_particles(self):
        """Animate particles on the canvas with optimized timing."""
        self.particle_canvas.delete('particle')
        
        particles_to_remove = []
        for particle in self.particles:
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['vy'] += 0.08  # Reduced gravity for smoother animation
            particle['life'] -= 1.5  # Faster decay
            
            if particle['life'] > 0:
                # Draw particle
                size = max(1, particle['life'] // 8)  # Smaller particles
                color = particle['color']
                
                self.particle_canvas.create_oval(
                    particle['x'] - size, particle['y'] - size,
                    particle['x'] + size, particle['y'] + size,
                    fill=color, outline='', tags='particle'
                )
            else:
                particles_to_remove.append(particle)
        
        # Remove dead particles
        for particle in particles_to_remove:
            self.particles.remove(particle)
        
        # Continue animation at reduced frequency (30 FPS instead of 60)
        if self.particles:  # Only continue if there are particles
            self.after(33, self.animate_particles)

    def clear_highlight(self, key):
        """Clear highlight for a specific key."""
        if key in self.key_to_button:
            self.animate_color_change(self.key_to_button[key], '#f0f0f0')
        if self.current_highlighted == key:
            self.current_highlighted = None

    def clear_all_highlights(self):
        """Clear all key highlights."""
        for btn in self.key_to_button.values():
            self.animate_color_change(btn, '#f0f0f0')
        self.current_highlighted = None

    def highlight_next_char(self, char):
        """Highlight the next character to type with a different color."""
        # Clear previous highlight
        if self.current_highlighted and self.current_highlighted in self.key_to_button:
            self.animate_color_change(self.key_to_button[self.current_highlighted], '#f0f0f0')

        # Highlight next character with blue color (different from pressed key yellow)
        if char in self.key_to_button:
            btn = self.key_to_button[char]
            self.animate_color_change(btn, '#87CEEB')  # Sky blue for next character
            self.current_highlighted = char
        elif char == ' ':  # Handle space
            if ' ' in self.key_to_button:
                btn = self.key_to_button[' ']
                self.animate_color_change(btn, '#87CEEB')  # Sky blue for next character
                self.current_highlighted = ' '

class ArabicTypingTutorGUI:
    """Main GUI class for the Arabic Typing Tutor application."""

    def __init__(self):
        gui_logger.info("Initializing Arabic Typing Tutor GUI")
        self.root = tk.Tk()
        self.root.title("Arabic Typing Tutor")
        self.root.geometry("1000x1000")  # Increased height to ensure all content is visible
        self.root.resizable(True, True)  # Make window resizable

        # Initialize managers
        gui_logger.debug("Initializing lesson manager, progress tracker, and audio feedback")
        self.lesson_manager = LessonManager()
        self.progress_tracker = ProgressTracker()
        self.audio_feedback = AudioFeedback()

        # Current lesson and typing state
        self.current_lesson = None
        self.typed_text = ""
        self.start_time = None
        self.errors = 0
        self.keyboard = None
        self.shift_pressed = False
        self.audio_var = tk.BooleanVar(value=True)
        self.title_color_index = 0

        # Bind shift keys
        self.root.bind('<KeyPress-Shift_L>', lambda e: self.set_shift(True))
        self.root.bind('<KeyPress-Shift_R>', lambda e: self.set_shift(True))
        self.root.bind('<KeyRelease-Shift_L>', lambda e: self.set_shift(False))
        self.root.bind('<KeyRelease-Shift_R>', lambda e: self.set_shift(False))

        self.setup_ui()
        gui_logger.info("GUI initialization completed")

    def setup_ui(self):
        """Set up the main user interface."""
        # Create main frame
        self.main_frame = ttk.Frame(self.root, padding="10")
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.main_frame.columnconfigure(1, weight=1)
        self.main_frame.rowconfigure(2, weight=1)

        # Title with animated gradient effect
        self.title_label = ttk.Label(self.main_frame, text="Arabic Typing Tutor",
                                   font=("Arial", 18, "bold"))
        self.title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Start title animation
        self.animate_title()

        # Lesson selection
        lesson_frame = ttk.LabelFrame(self.main_frame, text="Select Lesson", padding="5")
        lesson_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        lesson_frame.columnconfigure(0, weight=1)

        self.lesson_var = tk.StringVar()
        self.lesson_combo = ttk.Combobox(lesson_frame, textvariable=self.lesson_var,
                                        state="readonly")
        self.lesson_combo['values'] = list(self.lesson_manager.get_lesson_names())
        # Set default selection to first lesson
        if self.lesson_combo['values']:
            self.lesson_combo.set(self.lesson_combo['values'][0])
        self.lesson_combo.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))

        start_button = ttk.Button(lesson_frame, text="Start Lesson",
                                 command=self.start_lesson)
        start_button.grid(row=0, column=1)

        analytics_button = ttk.Button(lesson_frame, text="View Analytics",
                                     command=self.show_analytics)
        analytics_button.grid(row=0, column=2, padx=(5, 0))

        audio_check = ttk.Checkbutton(lesson_frame, text="Enable Audio", variable=self.audio_var)
        audio_check.grid(row=0, column=3, padx=(5, 0))

        # Typing area
        typing_frame = ttk.LabelFrame(self.main_frame, text="Typing Practice", padding="5")
        typing_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        typing_frame.columnconfigure(0, weight=1)
        typing_frame.rowconfigure(1, weight=1)

        # Target text display
        ttk.Label(typing_frame, text="Text to type:").grid(row=0, column=0, sticky=tk.W)
    
        
        self.target_text = ttk.Label(typing_frame, text="", font=("DejaVu Sans", 16),
                                    background='white', foreground='black', wraplength=600,
                                    anchor='w', justify='left', relief='sunken', padding=5)
        self.target_text.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        # Typing input
        ttk.Label(typing_frame, text="Your typing:").grid(row=3, column=0, sticky=tk.W)
        self.input_text = tk.Text(typing_frame, height=7, wrap=tk.WORD,
                                 font=("DejaVu Sans", 16), bg='white', fg='black')
        self.input_text.grid(row=4, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.input_text.bind('<KeyPress>', self.on_key_press)

        # Stats display
        stats_frame = ttk.LabelFrame(typing_frame, text="Typing Statistics", padding="5")
        stats_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        stats_frame.columnconfigure(0, weight=1)

        # Create a more structured stats layout
        stats_container = ttk.Frame(stats_frame)
        stats_container.pack(fill=tk.X, expand=True)

        # WPM display with animated progress
        wpm_frame = ttk.Frame(stats_container)
        wpm_frame.pack(fill=tk.X, pady=(0, 5))
        ttk.Label(wpm_frame, text="WPM:", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        self.wpm_progress = AnimatedProgressBar(wpm_frame, display_mode="wpm")
        self.wpm_progress.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        self.wpm_label = ttk.Label(wpm_frame, text="0", font=("Arial", 10))
        self.wpm_label.pack(side=tk.RIGHT)

        # Accuracy display with animated progress
        accuracy_frame = ttk.Frame(stats_container)
        accuracy_frame.pack(fill=tk.X, pady=(0, 5))
        ttk.Label(accuracy_frame, text="Accuracy:", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        self.accuracy_progress = AnimatedProgressBar(accuracy_frame)
        self.accuracy_progress.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        self.accuracy_label = ttk.Label(accuracy_frame, text="100%", font=("Arial", 10))
        self.accuracy_label.pack(side=tk.RIGHT)

        # Errors display
        errors_frame = ttk.Frame(stats_container)
        errors_frame.pack(fill=tk.X)
        ttk.Label(errors_frame, text="Errors:", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        self.errors_label = ttk.Label(errors_frame, text="0", font=("Arial", 10))
        self.errors_label.pack(side=tk.RIGHT)

        # Debug: Initialize WPM display with a test value
        self.wpm_label.config(text="Ready")
        self.wpm_progress.set_value(0, animate=False)

        # Control buttons
        button_frame = ttk.Frame(typing_frame)
        button_frame.grid(row=5, column=0, pady=(10, 0))

        self.finish_button = ttk.Button(button_frame, text="Finish Lesson",
                                       command=self.finish_lesson, state=tk.DISABLED)
        self.finish_button.grid(row=0, column=0, padx=(0, 10))

        self.retry_button = ttk.Button(button_frame, text="Retry",
                                      command=self.retry_lesson, state=tk.DISABLED)
        self.retry_button.grid(row=0, column=1)

        # Keyboard simulator
        keyboard_frame = ttk.LabelFrame(self.main_frame, text="Arabic Keyboard", padding="5")
        keyboard_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(6, 0))
        self.keyboard = KeyboardWidget(keyboard_frame)
        self.keyboard.pack()

    def start_lesson(self):
        """Start the selected lesson."""
        lesson_name = self.lesson_var.get()
        gui_logger.info(f"Starting lesson: {lesson_name}")
        
        if not lesson_name:
            gui_logger.warning("Attempted to start lesson without selecting one")
            messagebox.showwarning("Warning", "Please select a lesson first.")
            return

        with performance_timer("lesson_loading"):
            self.current_lesson = self.lesson_manager.get_lesson(lesson_name)
        
        if not self.current_lesson:
            gui_logger.error(f"Lesson not found: {lesson_name}")
            messagebox.showerror("Error", "Lesson not found.")
            return

        # Display target text
        self.target_text.config(text=self.current_lesson['text'])

        # Clear input
        self.input_text.delete(1.0, tk.END)
        self.typed_text = ""
        self.start_time = time.time()
        self.errors = 0

        # Clear keyboard highlights
        if self.keyboard:
            self.keyboard.clear_all_highlights()

        # Highlight the first character to type
        if self.keyboard and self.current_lesson['text']:
            first_char = self.current_lesson['text'][0]
            self.keyboard.highlight_next_char(first_char)

        # Enable buttons
        self.finish_button.config(state=tk.NORMAL)
        self.retry_button.config(state=tk.NORMAL)

        # Focus on input
        self.input_text.focus()
        
        gui_logger.info(f"Lesson '{lesson_name}' started successfully")

    def on_key_press(self, event):
        """Handle key press events during typing."""
        with performance_timer("key_press_handling"):
            # Play keyboard click sound for every key press
            if self.audio_var.get() and self.audio_feedback:
                self.audio_feedback.play_key_press()

            # Highlight the pressed key on the keyboard
            if self.keyboard:
                key = event.char
                if key == ' ':  # Space
                    self.keyboard.highlight_key(' ')
                elif key in self.keyboard.key_to_button:
                    self.keyboard.highlight_key(key)

            if not self.current_lesson or not self.start_time:
                return

            # Allow the key to be processed (don't return 'break')

            # After a short delay, update stats (since text hasn't updated yet)
            self.root.after(10, self.update_stats)

    def set_shift(self, pressed):
        """Set shift state and update keyboard display."""
        self.shift_pressed = pressed
        if self.keyboard:
            self.keyboard.update_display(pressed)

    def update_stats(self):
        """Update typing statistics after key press."""
        with performance_timer("stats_update"):
            if not self.current_lesson or not self.start_time:
                return

            current_input = self.input_text.get(1.0, tk.END).strip()
            target = self.current_lesson['text']

            # Check if last character was correct
            if len(current_input) > len(self.typed_text):
                # New character typed
                last_char_index = len(self.typed_text)
                if last_char_index < len(target):
                    expected_char = target[last_char_index]
                    typed_char = current_input[last_char_index]
                    if self.audio_var.get():
                        if typed_char == expected_char:
                            self.audio_feedback.play_correct()
                        else:
                            self.audio_feedback.play_incorrect()

            # Update typed text
            self.typed_text = current_input

            # Highlight next character to type
            if self.keyboard and len(self.typed_text) < len(target):
                next_char = target[len(self.typed_text)]
                self.keyboard.highlight_next_char(next_char)
            elif self.keyboard and len(self.typed_text) >= len(target):
                # Clear highlight when lesson is complete
                self.keyboard.clear_all_highlights()

            # Calculate stats
            elapsed_time = time.time() - self.start_time
            # Use characters per minute for more accurate measurement with short texts
            chars_typed = len(current_input)
            cpm = int((chars_typed / elapsed_time) * 60) if elapsed_time > 0 else 0
            # Convert CPM to WPM (assuming average word length of 5 characters)
            wpm = int(cpm / 5) if cpm > 0 else 0

            # Calculate accuracy and errors
            min_len = min(len(current_input), len(target))
            correct_chars = sum(1 for i in range(min_len) if current_input[i] == target[i])
            accuracy = (correct_chars / len(target)) * 100 if len(target) > 0 else 100
            self.errors = len(current_input) - correct_chars

            # Update labels and progress bars
            self.wpm_label.config(text=f"{wpm}")
            self.accuracy_label.config(text=f"{accuracy:.1f}%")
            self.errors_label.config(text=f"{self.errors}")

            # Animate progress bars
            self.wpm_progress.set_value(wpm)  # Show actual WPM value
            self.accuracy_progress.set_value(accuracy)

            # Check if finished
            if current_input == target:
                self.finish_lesson()

    def finish_lesson(self):
        """Finish the current lesson and save progress."""
        if not self.current_lesson or not self.start_time:
            gui_logger.warning("Attempted to finish lesson without active lesson")
            return

        elapsed_time = time.time() - self.start_time
        # Use characters per minute for consistency
        chars_typed = len(self.typed_text)
        cpm = int((chars_typed / elapsed_time) * 60) if elapsed_time > 0 else 0
        # Convert CPM to WPM (assuming average word length of 5 characters)
        wpm = int(cpm / 5) if cpm > 0 else 0

        target = self.current_lesson['text']
        min_len = min(len(self.typed_text), len(target))
        correct_chars = sum(1 for i in range(min_len) if self.typed_text[i] == target[i])
        accuracy = (correct_chars / len(target)) * 100 if len(target) > 0 else 100

        gui_logger.info(f"Lesson '{self.current_lesson['name']}' completed - WPM: {wpm}, Accuracy: {accuracy:.1f}%, Errors: {self.errors}")

        # Save progress
        with performance_timer("progress_save"):
            self.progress_tracker.save_progress(self.current_lesson['name'], wpm, accuracy, self.errors)

        # Play completion sound
        if self.audio_var.get():
            self.audio_feedback.play_completion()

        # Show celebration animation
        self.show_celebration()

        # Show results
        messagebox.showinfo("Lesson Complete",
                           f"Lesson: {self.current_lesson['name']}\n"
                           f"WPM: {wpm}\n"
                           f"Accuracy: {accuracy:.1f}%\n"
                           f"Errors: {self.errors}")

        # Reset
        self.current_lesson = None
        self.start_time = None
        self.finish_button.config(state=tk.DISABLED)
        self.retry_button.config(state=tk.DISABLED)
        
        gui_logger.info("Lesson completion handling finished")

    def retry_lesson(self):
        """Retry the current lesson."""
        if self.current_lesson:
            self.start_lesson()

    def show_analytics(self):
        """Show advanced analytics window with charts and statistics."""
        gui_logger.info("Opening analytics window")
        
        analytics_window = tk.Toplevel(self.root)
        analytics_window.title("Typing Analytics")
        analytics_window.geometry("900x700")

        # Create notebook for different analytics tabs
        notebook = ttk.Notebook(analytics_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Overview tab
        overview_frame = ttk.Frame(notebook)
        notebook.add(overview_frame, text="Overview")

        # Progress tab
        progress_frame = ttk.Frame(notebook)
        notebook.add(progress_frame, text="Progress Charts")

        # Statistics tab
        stats_frame = ttk.Frame(notebook)
        notebook.add(stats_frame, text="Detailed Stats")

        # Achievements tab
        achievements_frame = ttk.Frame(notebook)
        notebook.add(achievements_frame, text="Achievements")

        with performance_timer("analytics_creation"):
            self.create_overview_tab(overview_frame)
            self.create_progress_tab(progress_frame)
            self.create_stats_tab(stats_frame)
            self.create_achievements_tab(achievements_frame)
        
        gui_logger.info("Analytics window created successfully")

    def create_overview_tab(self, parent):
        """Create the overview tab with summary statistics."""
        with performance_timer("overview_tab_creation"):
            # Get overall statistics
            overall_stats = self.progress_tracker.get_average_stats()

            # Create summary labels
            summary_frame = ttk.LabelFrame(parent, text="Overall Statistics", padding=10)
            summary_frame.pack(fill=tk.X, pady=(0, 10))

            ttk.Label(summary_frame, text=f"Total Sessions: {overall_stats['total_sessions']}",
                     font=("Arial", 12)).grid(row=0, column=0, sticky=tk.W, pady=2)
            ttk.Label(summary_frame, text=f"Average WPM: {overall_stats['avg_wpm']:.1f}",
                     font=("Arial", 12)).grid(row=1, column=0, sticky=tk.W, pady=2)
            ttk.Label(summary_frame, text=f"Average Accuracy: {overall_stats['avg_accuracy']:.1f}%",
                     font=("Arial", 12)).grid(row=2, column=0, sticky=tk.W, pady=2)
            ttk.Label(summary_frame, text=f"Average Errors: {overall_stats['avg_errors']:.1f}",
                     font=("Arial", 12)).grid(row=3, column=0, sticky=tk.W, pady=2)

            # Recent sessions
            recent_frame = ttk.LabelFrame(parent, text="Recent Sessions", padding=10)
            recent_frame.pack(fill=tk.BOTH, expand=True)

            # Create treeview for recent sessions
            columns = ("Lesson", "WPM", "Accuracy", "Errors", "Date")
            tree = ttk.Treeview(recent_frame, columns=columns, show="headings", height=10)

            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=100)

            # Get recent progress
            recent_progress = self.progress_tracker.get_progress_history(limit=20)
            for progress in recent_progress:
                tree.insert("", tk.END, values=progress)

            # Add scrollbar
            scrollbar = ttk.Scrollbar(recent_frame, orient=tk.VERTICAL, command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)

            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def create_progress_tab(self, parent):
        """Create the progress tab with charts."""
        try:
            import matplotlib.pyplot as plt
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        except ImportError:
            ttk.Label(parent, text="Matplotlib is required for charts.\nInstall with: pip install matplotlib",
                     font=("Arial", 12)).pack(pady=20)
            return

        # Get daily progress data
        daily_data = self.progress_tracker.get_daily_progress(days=14)

        if not daily_data:
            ttk.Label(parent, text="No progress data available yet.",
                     font=("Arial", 12)).pack(pady=20)
            return

        # Create figure with subplots
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(10, 8))
        fig.tight_layout(pad=3.0)

        # Prepare data
        dates = [item['date'] for item in daily_data]
        wpm_values = [item['avg_wpm'] for item in daily_data]
        accuracy_values = [item['avg_accuracy'] for item in daily_data]
        sessions = [item['sessions'] for item in daily_data]

        # WPM Progress
        ax1.plot(dates, wpm_values, marker='o', color='blue', linewidth=2)
        ax1.set_title('WPM Progress (Last 14 Days)')
        ax1.set_ylabel('Words Per Minute')
        ax1.grid(True, alpha=0.3)
        ax1.tick_params(axis='x', rotation=45)

        # Accuracy Progress
        ax2.plot(dates, accuracy_values, marker='s', color='green', linewidth=2)
        ax2.set_title('Accuracy Progress (Last 14 Days)')
        ax2.set_ylabel('Accuracy (%)')
        ax2.grid(True, alpha=0.3)
        ax2.tick_params(axis='x', rotation=45)

        # Sessions per day
        ax3.bar(dates, sessions, color='orange', alpha=0.7)
        ax3.set_title('Daily Sessions (Last 14 Days)')
        ax3.set_ylabel('Number of Sessions')
        ax3.tick_params(axis='x', rotation=45)

        # Combined WPM and Accuracy
        ax4.plot(dates, wpm_values, marker='o', color='blue', label='WPM', linewidth=2)
        ax4.set_ylabel('WPM', color='blue')
        ax4.tick_params(axis='y', labelcolor='blue')

        ax4_twin = ax4.twinx()
        ax4_twin.plot(dates, accuracy_values, marker='s', color='red', label='Accuracy', linewidth=2)
        ax4_twin.set_ylabel('Accuracy (%)', color='red')
        ax4_twin.tick_params(axis='y', labelcolor='red')

        ax4.set_title('WPM vs Accuracy Trend')
        ax4.tick_params(axis='x', rotation=45)
        ax4.grid(True, alpha=0.3)

        # Create canvas
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def create_stats_tab(self, parent):
        """Create the detailed statistics tab."""
        # Get statistics by lesson
        lessons = self.lesson_manager.get_lesson_names()

        stats_frame = ttk.LabelFrame(parent, text="Statistics by Lesson", padding=10)
        stats_frame.pack(fill=tk.BOTH, expand=True)

        # Create treeview for lesson statistics
        columns = ("Lesson", "Sessions", "Avg WPM", "Avg Accuracy", "Best WPM", "Best Accuracy")
        tree = ttk.Treeview(stats_frame, columns=columns, show="headings", height=15)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)

        # Get stats for each lesson
        for lesson_name in lessons:
            lesson_stats = self.progress_tracker.get_average_stats(lesson_name)
            if lesson_stats['total_sessions'] > 0:
                # Get best scores
                progress_data = self.progress_tracker.get_progress_history(lesson_name, limit=1000)
                best_wpm = max((p[1] for p in progress_data), default=0)
                best_accuracy = max((p[2] for p in progress_data), default=0)

                tree.insert("", tk.END, values=(
                    lesson_name,
                    lesson_stats['total_sessions'],
                    f"{lesson_stats['avg_wpm']:.1f}",
                    f"{lesson_stats['avg_accuracy']:.1f}%",
                    best_wpm,
                    f"{best_accuracy:.1f}%"
                ))

        # Add scrollbar
        scrollbar = ttk.Scrollbar(stats_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def create_achievements_tab(self, parent):
        """Create the achievements tab."""
        achievements = self.progress_tracker.get_achievements()

        if not achievements:
            ttk.Label(parent, text="No achievements unlocked yet.\nComplete lessons to earn achievements!",
                     font=("Arial", 12)).pack(pady=20)
            return

        # Create frame for achievements
        achievements_frame = ttk.Frame(parent)
        achievements_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Display achievements
        for i, (name, description, date) in enumerate(achievements):
            achievement_frame = ttk.LabelFrame(achievements_frame, text=f"🏆 {name}", padding=10)
            achievement_frame.pack(fill=tk.X, pady=(0, 5))

            ttk.Label(achievement_frame, text=description, font=("Arial", 10)).pack(anchor=tk.W)
            ttk.Label(achievement_frame, text=f"Unlocked: {date}", font=("Arial", 8, "italic")).pack(anchor=tk.W)

    def animate_title(self):
        """Animate the title with color transitions at reduced frequency."""
        self.update_title_color()

    def update_title_color(self):
        """Update the title color for animation."""
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']
        color = colors[self.title_color_index % len(colors)]
        self.title_label.config(foreground=color)
        self.title_color_index += 1
        # Change color every 5 seconds instead of 2
        self.root.after(5000, self.update_title_color)

    def show_celebration(self):
        """Show celebration animation for lesson completion."""
        # Create celebration window
        celebration = tk.Toplevel(self.root)
        celebration.title("")
        celebration.geometry("400x300")
        celebration.overrideredirect(True)  # Remove window decorations
        celebration.attributes('-topmost', True)  # Keep on top
        
        # Center the window
        x = self.root.winfo_x() + self.root.winfo_width() // 2 - 200
        y = self.root.winfo_y() + self.root.winfo_height() // 2 - 150
        celebration.geometry(f"+{x}+{y}")
        
        # Create canvas for celebration
        canvas = tk.Canvas(celebration, width=400, height=300, bg='white', highlightthickness=0)
        canvas.pack()
        
        # Celebration text
        canvas.create_text(200, 100, text="🎉 Excellent! 🎉", 
                          font=("Arial", 24, "bold"), fill="#FF6B6B")
        canvas.create_text(200, 140, text="Lesson Completed!", 
                          font=("Arial", 16), fill="#4ECDC4")
        
        # Animated confetti
        confetti = []
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']
        
        for _ in range(50):
            x = random.randint(0, 400)
            y = random.randint(0, 300)
            vx = random.uniform(-2, 2)
            vy = random.uniform(-3, -1)
            color = random.choice(colors)
            confetti.append({'x': x, 'y': y, 'vx': vx, 'vy': vy, 'color': color})
        
        def animate_confetti():
            canvas.delete('confetti')
            for particle in confetti:
                particle['x'] += particle['vx']
                particle['y'] += particle['vy']
                particle['vy'] += 0.03  # Reduced gravity
                
                # Bounce off edges
                if particle['x'] < 0 or particle['x'] > 400:
                    particle['vx'] *= -0.9  # More damping
                if particle['y'] > 300:
                    particle['y'] = 300
                    particle['vy'] *= -0.9
                
                size = random.randint(2, 6)  # Smaller particles
                canvas.create_oval(
                    particle['x'] - size, particle['y'] - size,
                    particle['x'] + size, particle['y'] + size,
                    fill=particle['color'], outline='', tags='confetti'
                )
            
            celebration.after(50, animate_confetti)  # Reduced frequency (20 FPS)
        
        animate_confetti()
        
        # Auto-close after 3 seconds
        celebration.after(3000, celebration.destroy)

    def run(self):
        """Start the GUI main loop."""
        gui_logger.info("Starting GUI main loop")
        try:
            self.root.mainloop()
        except Exception as e:
            gui_logger.error(f"Error in GUI main loop: {e}", exc_info=True)
            raise
        finally:
            gui_logger.info("GUI main loop ended, cleaning up resources")
            self.audio_feedback.cleanup()
            self.progress_tracker.close()
            gui_logger.info("Resource cleanup completed")