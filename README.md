# Arabic Typing Tutor

A comprehensive Arabic typing tutor application built with Python and Tkinter.

## ✨ Features

### 🎯 Interactive Lessons & Practice
- **6 Built-in Lessons** covering alphabet, vocabulary, sentences, numbers, and Quranic text
- **Real-time Typing Practice** with instant visual feedback
- **Progressive Difficulty** from basic letters to complex sentences
- **Custom Lesson Support** via JSON configuration

### ⌨️ Visual Arabic Keyboard
- **Interactive Keyboard Display** showing full Arabic layout
- **Real-time Key Highlighting** during typing
- **Particle Effects** for correct typing feedback
- **Shift State Visualization** with layout switching
- **Space Bar Highlighting** for better awareness

### 📊 Advanced Statistics & Analytics
- **Live WPM Calculation** with animated progress bars
- **Accuracy Tracking** with real-time percentage updates
- **Error Counting** and detailed mistake analysis
- **Performance Charts** using matplotlib:
  - WPM progress over time
  - Accuracy trends
  - Daily session frequency
  - Combined performance graphs
- **Achievement System** with unlockable badges

### 🔊 Audio Feedback System
- **Toggleable Audio** (can be turned on/off)
- **Key Press Sounds** for every keystroke
- **Correct/Incorrect Feedback** with distinct sounds
- **Completion Celebrations** with special audio cues
- **Cross-platform Support** using pygame

### 💾 Progress Tracking
- **SQLite Database** for persistent progress storage
- **Comprehensive Statistics** by lesson and overall
- **Progress History** with detailed session logs
- **Achievement Tracking** with milestone rewards
- **Export Capabilities** for data analysis

### 🎮 Gamification & UX
- **Animated Progress Bars** with smooth transitions
- **Celebration Animations** for lesson completion
- **Colorful Title Animation** with gradient effects
- **Modern GUI Design** with themed tkinter widgets
- **Performance Monitoring** throughout the application

## 🚀 Installation

### Prerequisites
- **Python 3.6+** required
- **tkinter** (usually included with Python, but may need separate installation on Linux)

### Setup Steps
1. **Clone or download** this repository
2. **Create virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
## Arabic Typing Tutor

A lightweight, open-source Arabic typing tutor built with Python and Tkinter. It provides interactive lessons, a visual Arabic keyboard, real-time statistics, audio feedback, and persistent progress tracking.

Key goals:
- Help learners practice Arabic letters, words, numbers and longer texts
- Provide immediate visual/audio feedback and progress analytics
- Allow custom lessons through a simple JSON format

## Features

- Interactive lessons (6 built-in) from beginner to advanced
- Visual Arabic keyboard with key highlighting
- Live statistics: WPM, accuracy, error counts
- Audio feedback (toggleable) via pygame
- Persistent progress saved in SQLite (`progress.db`)
- Analytics charts (matplotlib)
- Custom lessons via `lessons.json`

## Requirements

- Python 3.6+
- tkinter (usually included; on some Linux distributions install `python3-tk`)
- See `requirements.txt` for optional packages (pygame, matplotlib, psutil)

## Quick Install

1. Clone the repository and change into the project folder:

   git clone <repo-url>
   cd arabic_typing

2. (Recommended) Create and activate a virtual environment:

   python -m venv .venv
   source .venv/bin/activate

3. Install Python dependencies:

   pip install -r requirements.txt

4. On Debian/Ubuntu, if tkinter is missing:

   sudo apt-get install python3-tk

## Running the app

Start the main application (launches the GUI):

```bash
python main.py
```

Or run the GUI module directly:

```bash
python gui.py
```

## Lessons

The app ships with six lessons covering:

1. Basic Arabic letters
2. Simple words and phrases
3. Arabic numerals
4. Sentence-level practice
5. Diacritics and special characters
6. Advanced text / Quranic sample

To add custom lessons, edit `lessons.json` and follow the existing structure. Example entry:

```json
{
  "custom_lesson": {
    "name": "Custom Lesson",
    "description": "Short description",
    "difficulty": "beginner",
    "text": "مرحبا بالعالم"
  }
}
```

## Project layout

Important files:

- `main.py` — application entry point
- `gui.py` — GUI and keyboard widgets
- `lessons.py` — lesson loading and management
- `progress.py` — SQLite progress storage
- `audio.py` — audio feedback
- `lessons.json` — lesson definitions

## Contributing

Contributions are welcome. Suggested workflow:

1. Fork the repository
2. Create a branch for your change
3. Add tests where applicable and run them
4. Open a pull request with a clear description of the change

See `CONTRIBUTING.md` for more details.

## License

This project is licensed under the MIT License — see the `LICENSE` file.

## Support

If you encounter issues, include logs from the `logs/` directory and open an issue on the repository with steps to reproduce.

---

Built with ❤️ for learners of Arabic.


- **Export Capabilities** for data analysis

## Lessons

### 🎮 Gamification & UX

1. **Basic Arabic Letters**: Learn the fundamental Arabic alphabet- **Animated Progress Bars** with smooth transitions

2. **Simple Words**: Practice common Arabic words- **Celebration Animations** for lesson completion

3. **Arabic Numbers**: Master Arabic numerals- **Colorful Title Animation** with gradient effects

4. **Common Phrases**: Learn everyday Arabic expressions- **Modern GUI Design** with themed tkinter widgets

5. **Arabic Diacritics**: Practice text with diacritical marks- **Performance Monitoring** throughout the application

6. **Advanced Text**: Longer Arabic text for advanced practice

## 🚀 Installation

## Keyboard Layout

### Prerequisites

The application uses a standard Arabic QWERTY keyboard layout:- **Python 3.6+** required

- **tkinter** (usually included with Python, but may need separate installation on Linux)

- **Normal mode**: Arabic letters and numbers

- **Shift mode**: Arabic diacritics, symbols, and special characters### Setup Steps



## Features1. **Clone or download** this repository

2. **Create virtual environment** (recommended):

- **Visual Feedback**: Keys highlight as you type   ```bash

- **Real-time Stats**: Live WPM and accuracy updates   python -m venv .venv

- **Particle Effects**: Celebratory animations for correct typing   source .venv/bin/activate  # On Windows: .venv\Scripts\activate

- **Progress Saving**: All sessions are automatically saved   ```

- **Analytics**: View detailed progress charts and statistics3. **Install dependencies**:

   ```bash

## File Structure   pip install -r requirements.txt

   ```

```

arabic_typing/### System-Specific Notes

├── main.py              # Application launcher

├── gui.py               # Main GUI application**Linux (Ubuntu/Debian)**:

├── lessons.py           # Lesson management```bash

├── progress.py          # Progress tracking and databasesudo apt-get install python3-tk

├── audio.py             # Audio feedback system```

├── logging_system.py    # Logging configuration

├── lessons.json         # Lesson data**macOS**: tkinter comes pre-installed with Python

├── progress.db          # SQLite database (created automatically)

└── logs/                # Log files (created automatically)**Windows**: tkinter comes pre-installed with Python

```

## 🎮 Usage

## License

1. **Launch the application**:

This project is open source and available under the MIT License.   ```bash
   python main.py
   ```

2. **Select a lesson** from the dropdown menu in the top section

3. **Toggle audio** on/off using the checkbox (enabled by default)

4. **Click "Start Lesson"** to begin practicing

5. **Type the Arabic text** displayed in the target area:
   - Watch the **visual keyboard** highlight pressed keys
   - Monitor **live statistics** (WPM, accuracy, errors)
   - Listen for **audio feedback** (if enabled)

6. **Complete the lesson** to:
   - Save your progress automatically
   - View celebration animation
   - Unlock achievements
   - Access detailed analytics

7. **View Analytics** anytime using the "View Analytics" button for comprehensive progress charts

## 📚 Lesson Content

The application includes **6 carefully designed lessons**:

### 🏛️ Arabic Alphabet - Part 1
**Difficulty**: Beginner
- Learn the first half of the Arabic alphabet
- Letters: أ ب ت ث ج ح خ د ذ ر ز س ش ص ض ط ظ ع غ ف ق ك ل م ن ه و ي

### 🏛️ Arabic Alphabet - Part 2
**Difficulty**: Beginner
- Master diacritics and special characters
- Includes: ء آ أ إ ؤ ئ اً ً ٌ ٍ َ ُ ِ ّ ْ

### 💬 Common Arabic Words
**Difficulty**: Intermediate
- Everyday vocabulary practice
- Phrases: مرحبا كيف حالك أنا بخير شكرا لك مع السلامة

### 📝 Simple Arabic Sentences
**Difficulty**: Intermediate
- Build sentence-level typing skills
- Complete sentences with proper grammar

### 🔢 Arabic Numbers
**Difficulty**: Beginner
- Eastern Arabic numerals
- Digits: ٠ ١ ٢ ٣ ٤ ٥ ٦ ٧ ٨ ٩

### 📖 Quranic Verse Sample
**Difficulty**: Advanced
- Practice with religious text
- Basmala: بِسْمِ اللَّهِ الرَّحْمَنِ الرَّحِيمِ

## 📈 Progress & Analytics

### Database Storage
- **Automatic Saving**: Progress stored in `progress.db`
- **Session Tracking**: Every practice session recorded
- **Statistics by Lesson**: Individual performance per lesson
- **Overall Progress**: Cumulative improvement metrics

### Analytics Dashboard
Access comprehensive charts showing:
- **WPM Trends**: Progress over days/weeks
- **Accuracy Graphs**: Improvement in typing accuracy
- **Session Frequency**: Practice consistency
- **Performance Correlation**: WPM vs accuracy relationships

### Achievement System
- **Badge Unlocks**: Milestones for motivation
- **Progress Milestones**: Goals and rewards
- **Streak Tracking**: Consistent practice recognition

## 🛠️ Technical Architecture

### Core Components
- **`main.py`**: Application entry point with performance monitoring
- **`gui.py`**: Main GUI with animated components and keyboard widget
- **`lessons.py`**: Lesson management and JSON data handling
- **`progress.py`**: SQLite database operations
- **`audio.py`**: pygame-based sound system
- **`logging_system.py`**: Comprehensive logging and performance profiling

### Dependencies
- **tkinter**: GUI framework (standard library)
- **sqlite3**: Database (standard library)
- **pygame**: Audio processing
- **matplotlib**: Data visualization
- **psutil**: Performance monitoring

### Performance Features
- **Built-in Profiling**: `@performance_timer` decorator throughout
- **Memory Monitoring**: Resource usage tracking
- **Optimized Animations**: 30 FPS for smooth performance
- **Efficient Database**: Connection pooling and smart queries

## 🔧 Customization

### Adding Custom Lessons
Edit `lessons.json` to add new lessons:
```json
{
  "Your Custom Lesson": {
    "name": "Your Custom Lesson",
    "description": "Description of your lesson",
    "difficulty": "beginner|intermediate|advanced",
    "text": "Your Arabic text here"
  }
}
```

### Advanced Customization
- Modify keyboard layouts in `gui.py`
- Adjust audio settings in `audio.py`
- Customize UI themes and colors
- Extend analytics with additional charts

## 🤝 Contributing

We welcome contributions! Areas for improvement:

### Content Development
- Add more Arabic lesson content
- Create specialized lessons (business, academic, etc.)
- Include regional dialect variations

### Feature Enhancements
- Additional keyboard layouts
- Advanced statistics and insights
- Cloud synchronization
- Multi-language UI support

### Technical Improvements
- Unit test coverage
- Performance optimizations
- Cross-platform compatibility
- Mobile/web versions

### How to Contribute
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source. See LICENSE file for details.

## 🆘 Support & Issues

### Getting Help
- **Documentation**: Check this README and `grok.md` for detailed context
- **Logs**: Check `logs/` directory for debugging information
- **Performance**: Built-in performance monitoring provides detailed metrics

### Reporting Issues
- Create an issue on the repository
- Include system information and error logs
- Describe steps to reproduce the problem

### Feature Requests
- Use the repository's issue tracker
- Provide detailed use case descriptions
- Include mockups or examples when possible

---

**Built with ❤️ for Arabic language learners worldwide**

*Real-time feedback • Visual learning • Progress tracking • Achievement system*