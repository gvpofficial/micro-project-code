<div align="center">

<img src="assets/readme/hero.svg" alt="Micro Project Code Repository - 14 Interactive Python Applications in AI, Computer Vision, Machine Learning, and Desktop GUI" width="100%">

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/Streamlit-1.30%2B-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/MediaPipe-Vision-0097A7?style=for-the-badge&logo=google&logoColor=white" alt="MediaPipe">
  <img src="https://img.shields.io/badge/Google_GenAI-Gemini_2.5-4285F4?style=for-the-badge&logo=google&logoColor=white" alt="Google GenAI">
  <img src="https://img.shields.io/badge/Scikit--Learn-ML-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" alt="Scikit-Learn">
  <img src="https://img.shields.io/badge/OpenCV-Computer_Vision-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" alt="OpenCV">
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="MIT License">
</p>

**A curated monorepo of 14 hands-on, ready-to-run Python micro-projects.**  
From real-time webcam gesture controllers and multimodal LLM agents to predictive ML pipelines and cryptographic desktop tools.

[Quick Start](#-quick-start) • [Architecture](#-architecture) • [Project Catalog](#-project-catalog) • [API Security](#-api-key-configuration) • [Repository Map](#-repository-map)

</div>

---

## ⚡ Quick Start

Clone the repository and set up a clean Python virtual environment to run any project in seconds.

### 1. Clone & Set Up Environment

```bash
# Clone the repository
git clone https://github.com/your-username/micro-project-code-repository.git
cd micro-project-code-repository

# Create & activate a virtual environment
# Windows (PowerShell):
python -m venv venv
venv\Scripts\Activate.ps1

# Linux / macOS:
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

You can install all required dependencies across the entire collection with a single command:

```bash
pip install streamlit google-genai langchain langchain-google-genai PyPDF2 joblib scikit-learn pandas numpy ipykernel pillow qrcode mediapipe pynput opencv-python
```

### 3. Launch Any Prototype

Pick an app and run it immediately:

```bash
# 🤖 Run the Gemini Conversational Assistant
streamlit run chatapp/app.py

# 🎹 Run the MediaPipe Air Piano (requires webcam)
python air_piano/piano.py

# 🔐 Launch the LSB Steganography Encryption Suite
python single_code_files/steg_tool.py

# 📈 Launch the Student Grade Prediction ML App
streamlit run gradeprediction/App.py
```

---

## 🏛️ Architecture

The repository is structured into four decoupled layers, allowing each micro-project to remain lightweight, independently testable, and self-contained without monolithic coupling.

<div align="center">
  <img src="assets/readme/architecture.svg" alt="Micro Project System Architecture Diagram showing Inputs, Processing Engines, Presentation Layer, and Interactive Deliverables" width="100%">
</div>

---

## 📂 Project Catalog

Each application is organized by domain, accompanied by its core files, dependencies, and immediate execution commands.

```
├── 🤖 1. Generative AI & Intelligent Agents
├── 👁️ 2. Computer Vision & Gesture Control
├── 📊 3. Machine Learning & Data Intelligence
├── 🖥️ 4. Desktop GUI & Cryptography Utilities
└── 🧮 5. Classic Logic & Interactive Apps
```

---

### 1. 🤖 Generative AI & Intelligent Agents

AI-powered applications utilizing the modern **Google GenAI SDK (`google-genai`)** with Gemini models and **LangChain** orchestration.

#### 💬 Gemini Chatbot
*   **Directory:** [`chatapp`](./chatapp) | **Main File:** [`chatapp/app.py`](./chatapp/app.py)
*   **Description:** An interactive conversational assistant built with Streamlit and Gemini 2.5 Flash, providing fluid natural language dialog.
*   **Run:**
    ```bash
    streamlit run chatapp/app.py
    ```

#### 📄 ATS Resume Analyzer
*   **Directory:** [`resume_analyzer`](./resume_analyzer) | **Main File:** [`resume_analyzer/resume_analyzer.py`](./resume_analyzer/resume_analyzer.py)
*   **Description:** Upload PDF resumes to automatically extract text using `PyPDF2`, evaluate content against job descriptions, and generate ATS compatibility scores and actionable improvements.
*   **Run:**
    ```bash
    streamlit run resume_analyzer/resume_analyzer.py
    ```

#### 🍎 Kerala Nutrition Planner
*   **Directory:** [`nutrition_planner`](./nutrition_planner) | **Main File:** [`nutrition_planner/app.py`](./nutrition_planner/app.py)
*   **Description:** Calculates Basal Metabolic Rate (BMR) and Total Daily Energy Expenditure (TDEE), then prompts Gemini to generate a healthy, traditional 7-day Kerala meal plan (Matta rice, Idly, Upma, Thoran).
*   **Run:**
    ```bash
    streamlit run nutrition_planner/app.py
    ```

#### 🎯 AI Interview Evaluator
*   **Directory:** [`ai_evaluator`](./ai_evaluator) | **Key Files:** [`01_level1.py`](./ai_evaluator/01_level1.py), [`02_level2.py`](./ai_evaluator/02_level2.py), [`03_level1_langchain_version.py`](./ai_evaluator/03_level1_langchain_version.py), [`04_level2_langchain_version.py`](./ai_evaluator/04_level2_langchain_version.py)
*   **Description:** Progressive technical interview coaching toolkit. Generates custom interview questions based on candidate skillset and target role, then conducts multi-turn answer evaluations with scoring and constructive feedback using both raw GenAI and LangChain chains.
*   **Run:**
    ```bash
    # Level 1: CLI Question Generation
    python ai_evaluator/01_level1.py
    # Level 2: Full Multi-Turn Q&A Evaluation
    python ai_evaluator/02_level2.py
    ```

#### 🚀 Gemini Sandbox & Chat with History
*   **Directory:** [`simple_gemnini_app`](./simple_gemnini_app) | **Key Files:** [`gemini_app.py`](./simple_gemnini_app/gemini_app.py), [`uiappv1.py`](./simple_gemnini_app/uiappv1.py), [`uiapp_with_history.py`](./simple_gemnini_app/uiapp_with_history.py)
*   **Description:** Step-by-step SDK playground comparing CLI execution (`gemini-3.5-flash`), single-turn stateless Streamlit chat, and multi-turn session-state chat with full conversational history.
*   **Run:**
    ```bash
    streamlit run simple_gemnini_app/uiapp_with_history.py
    ```

#### 💡 AI Utility Chat
*   **Directory:** [`ai_utility_chat`](./ai_utility_chat) | **Main File:** [`ai_utility_chat/ai_utility.py`](./ai_utility_chat/ai_utility.py)
*   **Description:** A lightweight, prompt-engineered Streamlit utility companion designed for quick problem-solving and ideation.
*   **Run:**
    ```bash
    streamlit run ai_utility_chat/ai_utility.py
    ```

---

### 2. 👁️ Computer Vision & Gesture Control

Real-time human-computer interaction utilizing **OpenCV** and **Google MediaPipe** for webcam tracking, skeletal landmark analysis, and gesture-driven control.

#### 🎹 Air Piano Synthesizer
*   **Directory:** [`air_piano`](./air_piano) | **Main File:** [`air_piano/piano.py`](./air_piano/piano.py)
*   **Description:** A touchless virtual musical instrument. Uses MediaPipe Hands to detect index finger positions over on-screen piano keys, synthesizing musical notes (C to B across two octaves) via system audio with landmark smoothing.
*   **Run:**
    ```bash
    python air_piano/piano.py
    ```

#### 🎈 Balloon Pop Augmented Reality Game
*   **Directory:** [`baloon_pop`](./baloon_pop) | **Main File:** [`baloon_pop/baloonpop.py`](./baloon_pop/baloonpop.py)
*   **Description:** An interactive computer vision game. Colorful balloons float upward on the live webcam feed while MediaPipe's `hand_landmarker.task` tracks fingertip coordinates in real time. Pop balloons before they escape, with score multipliers and lives remaining.
*   **Run:**
    ```bash
    python baloon_pop/baloonpop.py
    ```

#### 🏎️ Virtual Steering Wheel Controller
*   **Directory:** [`virtual-steering-wheel-master`](./virtual-steering-wheel-master) | **Main File:** [`virtual-steering-wheel-master/steering_wheel.py`](./virtual-steering-wheel-master/steering_wheel.py)
*   **Description:** Turn your webcam into a physical game controller. Tracks two-hand rotation angles to simulate steering, while closed-fist gestures trigger braking and open palms handle acceleration via simulated keyboard arrow keys (`pynput`). Compatible with keyboard-driven racing games.
*   **Run:**
    ```bash
    python virtual-steering-wheel-master/steering_wheel.py
    ```

---

### 3. 📊 Machine Learning & Data Intelligence

Practical machine learning workflows covering data preprocessing, exploratory data analysis, and live model inference.

#### 🎓 Student Grade Predictor
*   **Directory:** [`gradeprediction`](./gradeprediction) | **Key Files:** [`gradeprediction/App.py`](./gradeprediction/App.py), [`gradeprediction/grade_prediction.ipynb`](./gradeprediction/grade_prediction.ipynb)
*   **Description:** An end-to-end classification system trained on student performance metrics (study hours, attendance, parental support, tutoring). The Jupyter Notebook handles preprocessing, StandardScaler normalization, and Scikit-Learn model export; the Streamlit app delivers real-time grade predictions (A, B, C, D).
*   **Run:**
    ```bash
    streamlit run gradeprediction/App.py
    ```

#### 🧹 Comprehensive Data Cleaning Workflow
*   **Directory:** [`data_cleaning`](./data_cleaning) | **Key Files:** [`student_data_cleaning.ipynb`](./data_cleaning/student_data_cleaning.ipynb), [`steps_codes.md`](./data_cleaning/steps_codes.md)
*   **Description:** A documented data science notebook outlining standard industry practices for tabular data: imputing null values, outlier remediation, categorical encoding, feature scaling, and preparation for ML model ingestion.

---

### 4. 🖥️ Desktop GUI & Cryptography Utilities

Standalone desktop applications built with Python's standard `tkinter` framework and the Pillow imaging library.

#### 🔒 Advanced LSB Steganography Suite
*   **Directory:** [`single_code_files`](./single_code_files) | **File:** [`single_code_files/steg_tool.py`](./single_code_files/steg_tool.py)
*   **Description:** A security suite that conceals confidential text messages inside image pixels (PNG, JPEG, BMP) using Least Significant Bit (LSB) embedding. Features password-derived SHA-256 key generation and XOR encryption with progress reporting.
*   **Run:**
    ```bash
    python single_code_files/steg_tool.py
    ```

#### 🎨 Custom QR Code Designer Kiosk
*   **Directory:** [`single_code_files`](./single_code_files) | **File:** [`single_code_files/qr_designer_gui.py`](./single_code_files/qr_designer_gui.py)
*   **Description:** Modern dark-mode kiosk for generating customized QR codes. Supports linear, radial, and horizontal gradient coloring, custom central logo embedding, transparency toggles, and high-resolution export.
*   **Run:**
    ```bash
    python single_code_files/qr_designer_gui.py
    ```

#### 🧠 Mind Reader Magic Game
*   **Directory:** [`single_code_files`](./single_code_files) | **File:** [`single_code_files/Mind_reader.py`](./single_code_files/Mind_reader.py)
*   *Designed by Team MCA @ NCERC.*
*   **Description:** An interactive mentalist magic trick based on modular arithmetic. Users choose a 2-digit number and perform basic calculations; the app then reveals their secret symbol with pulsing animation effects and confetti graphics.
*   **Run:**
    ```bash
    python single_code_files/Mind_reader.py
    ```

---

### 5. 🧮 Classic Logic & Interactive Apps

#### 🧮 Calculator Modules
*   **Directory:** [`calculator`](./calculator) | **Key Files:** [`cal.py`](./calculator/cal.py), [`tabcal.py`](./calculator/tabcal.py), [`add.py`](./calculator/add.py), [`sub.py`](./calculator/sub.py)
*   **Description:** Clean Streamlit calculation interfaces exploring single-view layouts, multi-tab operations, and component isolation.
*   **Run:**
    ```bash
    streamlit run calculator/cal.py
    # OR
    streamlit run calculator/tabcal.py
    ```

#### 🎯 Number Guessing Game
*   **Directory:** [`number_guessing_game`](./number_guessing_game) | **Main File:** [`number_guessing_game/app.py`](./number_guessing_game/app.py)
*   **Description:** Demonstrates `st.session_state` persistence in Streamlit. Users guess a randomly generated secret number with limited attempts, feedback hints, and win/loss state resets.
*   **Run:**
    ```bash
    streamlit run number_guessing_game/app.py
    ```

---

## 🔐 API Key Configuration

For security best practices, **never commit raw API keys to public repositories**. Several applications in this repository support automatic key discovery through environment variables:

### 1. Set Your Environment Variable

```bash
# Windows PowerShell:
$env:GEMINI_API_KEY="your-google-api-key-here"

# Windows Command Prompt:
set GEMINI_API_KEY=your-google-api-key-here

# Linux / macOS:
export GEMINI_API_KEY="your-google-api-key-here"
```

### 2. Standard Client Initialization

The applications instantiate the official Google GenAI client:

```python
import os
from google import genai

# Automatically detects the GEMINI_API_KEY environment variable
client = genai.Client()
```

> [!TIP]
> If you prefer setting keys within a local `.env` file, install `python-dotenv` (`pip install python-dotenv`) and invoke `load_dotenv()` at application launch.

---

## 🗺️ Repository Map

| # | Project Name | Directory / Path | Primary Tech Stack | Interface |
|---|:---|:---|:---|:---|
| 1 | **Gemini Chat** | [`chatapp/`](./chatapp) | Streamlit, Google GenAI (`gemini-2.5-flash`) | Web UI |
| 2 | **ATS Resume Analyzer** | [`resume_analyzer/`](./resume_analyzer) | Streamlit, PyPDF2, Google GenAI | Web UI |
| 3 | **Kerala Nutrition Planner** | [`nutrition_planner/`](./nutrition_planner) | Streamlit, Google GenAI, Dietetics Math | Web UI |
| 4 | **AI Interview Evaluator** | [`ai_evaluator/`](./ai_evaluator) | Python, Google GenAI, LangChain | CLI / Console |
| 5 | **Gemini SDK Playground** | [`simple_gemnini_app/`](./simple_gemnini_app) | Streamlit, Python CLI, Google GenAI | CLI + Web UI |
| 6 | **AI Utility Companion** | [`ai_utility_chat/`](./ai_utility_chat) | Streamlit, Google GenAI | Web UI |
| 7 | **Air Piano Synthesizer** | [`air_piano/`](./air_piano) | OpenCV, MediaPipe Hands, Winsound | Webcam Window |
| 8 | **Balloon Pop AR Game** | [`baloon_pop/`](./baloon_pop) | OpenCV, MediaPipe Tasks (`hand_landmarker`) | Webcam Window |
| 9 | **Virtual Steering Wheel** | [`virtual-steering-wheel-master/`](./virtual-steering-wheel-master) | OpenCV, MediaPipe, `pynput` | Webcam + Game Sim |
| 10 | **Student Grade Predictor** | [`gradeprediction/`](./gradeprediction) | Streamlit, Scikit-Learn, Pandas | Web UI |
| 11 | **Data Cleaning Pipeline** | [`data_cleaning/`](./data_cleaning) | Jupyter Notebook, Pandas, NumPy | Notebook |
| 12 | **LSB Steganography Suite** | [`single_code_files/steg_tool.py`](./single_code_files/steg_tool.py) | Tkinter, Pillow, SHA-256 / XOR | Desktop GUI |
| 13 | **QR Designer Kiosk** | [`single_code_files/qr_designer_gui.py`](./single_code_files/qr_designer_gui.py) | Tkinter, Pillow, `qrcode` | Desktop GUI |
| 14 | **Mind Reader Magician** | [`single_code_files/Mind_reader.py`](./single_code_files/Mind_reader.py) | Tkinter GUI, Python Math | Desktop GUI |
| 15 | **Calculator Modules** | [`calculator/`](./calculator) | Streamlit | Web UI |
| 16 | **Number Guessing Game** | [`number_guessing_game/`](./number_guessing_game) | Streamlit Session State | Web UI |

---

## 💻 System & Hardware Requirements

- **Python Version:** Python 3.9, 3.10, or 3.11 recommended.
- **Webcam:** Required for Computer Vision projects (`air_piano`, `baloon_pop`, `virtual-steering-wheel-master`).
- **Sound System:** The `air_piano` module uses Windows `winsound` by default; on non-Windows platforms, it will run without audio or can be linked to `pygame.mixer` / `simpleaudio`.
- **Operating Systems:** Fully cross-platform across Windows, macOS, and Linux (desktop GUI utilities require a display server).

---

## 📜 License

This repository is distributed under the [MIT License](LICENSE). Feel free to use, adapt, and build upon these prototypes for your own experiments and projects!
