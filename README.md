# Micro Project Code Repository

Welcome to the **Micro Project Code Repository**. This is a collection of interactive web applications, desktop GUI utilities, and machine learning demos built primarily using Python, Streamlit, Tkinter, and the Google GenAI SDK. These projects demonstrate a wide range of functionalities—from basic utility calculators and classic logic games to state-of-the-art AI-powered tools like resume analysis and personalized nutrition planners.

---

## 📂 Repository Overview

Below is a quick overview of the applications contained in this repository:

| Project / File | Interface & Core Technology | Description |
| :--- | :--- | :--- |
| 🧮 [calculator](./calculator) | Streamlit, Python | Simple arithmetic calculators with single-page and tabbed layouts. |
| 💬 [chatapp](./chatapp) | Streamlit, Gemini API (`google-genai`) | A conversational chatbot using the standard Gemini 2.5 Flash model. |
| 🎓 [gradeprediction](./gradeprediction) | Streamlit, Scikit-Learn, Jupyter | A predictive model that estimates student grades based on study habits and support. |
| 🎯 [number_guessing_game](./number_guessing_game) | Streamlit (Session State) | A stateful guess-the-number game with a limited number of attempts. |
| 🍎 [nutrition_planner](./nutrition_planner) | Streamlit, Gemini API (`google-genai`) | Calorie calculation and Kerala-cuisine weekly diet planning agent. |
| 📄 [resume_analyzer](./resume_analyzer) | Streamlit, PyPDF2, Gemini API | An ATS resume compatibility grader and improvement recommender. |
| 🚀 [simple_gemnini_app](./simple_gemnini_app) | Python CLI, Streamlit, Gemini API | Basic SDK integration tests, stateless UI chat, and stateful chatbot with history. |
| 🧠 [Mind_reader.py](./Mind_reader.py) | Desktop Tkinter GUI, Python | Interactive mentalist game that guesses the player's secret symbol using arithmetic. |
| 🎨 [qr_designer_gui.py](./qr_designer_gui.py) | Desktop Tkinter GUI, Pillow, `qrcode` | Advanced custom QR Code Kiosk Designer with gradients, logo embeds, and live preview. |
| 🔒 [steg_tool.py](./steg_tool.py) | Desktop Tkinter GUI, Pillow, Hashlib | Image steganography suite that encrypts and hides secret messages inside image pixels (LSB). |
| 🏎️ [virtual-steering-wheel-master](./virtual-steering-wheel-master) | OpenCV, MediaPipe, `pynput`, Python | Virtual steering wheel game controller that maps hand gestures on a webcam to arrow key presses (steering, gas, brake). |

---

## ⚙️ Global Installation & Prerequisites

To run any of the applications in this repository, you should have **Python 3.9 or higher** installed. Follow these steps to set up your environment:

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/micro-project-code-repository.git
cd micro-project-code-repository
```

### 2. Set Up a Virtual Environment (Recommended)
It is highly recommended to run these projects inside a virtual environment to manage dependencies cleanly.

**On Windows (Command Prompt / PowerShell):**
```powershell
python -m venv venv
venv\Scripts\activate
```

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install All Required Dependencies
Each project relies on a subset of packages. You can install all dependencies required across the workspace at once:
```bash
pip install streamlit google-genai PyPDF2 joblib scikit-learn pandas numpy ipykernel pillow qrcode mediapipe pynput
```

---

## 🛠️ Detailed Project Guides

### 1. 🧮 Calculator Application
A collection of simple calculator modules demonstrating how to capture numerical inputs and trigger operations using Streamlit buttons.

*   **Directory:** [calculator](./calculator)
*   **Key Files:**
    *   [cal.py](./calculator/cal.py): Single-page interface containing buttons for addition, subtraction, division, and multiplication.
    *   [tabcal.py](./calculator/tabcal.py): A tabbed interface separating operations into individual Streamlit tabs.
    *   [add.py](./calculator/add.py): Simple addition-only tool.
    *   [sub.py](./calculator/sub.py): Simple subtraction-only tool.
*   **Installation:**
    ```bash
    pip install streamlit
    ```
*   **How to Run:**
    ```bash
    streamlit run calculator/cal.py
    # OR
    streamlit run calculator/tabcal.py
    ```

---

### 2. 💬 Gemini Chat Application
A simple chatbot demonstrating integration with the Google GenAI SDK. Users can chat with the AI using `gemini-2.5-flash`.

*   **Directory:** [chatapp](./chatapp)
*   **Key Files:**
    *   [app.py](./chatapp/app.py): The main Chat application interface.
*   **Configuration:**
    Open [app.py](./chatapp/app.py) and configure your API key at line 4:
    ```python
    api_key = "Your-api-key"
    ```
*   **Installation:**
    ```bash
    pip install streamlit google-genai
    ```
*   **How to Run:**
    ```bash
    streamlit run chatapp/app.py
    ```

---

### 3. 🎓 Grade Prediction App
An end-to-end Machine Learning pipeline. It trains a classification model on synthetic student performance data using scikit-learn, exports the models, and loads them into a Streamlit interface for live predictions.

*   **Directory:** [gradeprediction](./gradeprediction)
*   **Key Files:**
    *   [App.py](./gradeprediction/App.py): Streamlit web app that gathers inputs (study hours, absences, tutoring status, parental support, extracurriculars) and displays the predicted grade ('A', 'B', 'C', 'D').
    *   [grade_prediction.ipynb](./gradeprediction/grade_prediction.ipynb): Jupyter Notebook containing data exploration, scaling, training, evaluation, and serialization code.
    *   `synthetic_student_performance.csv`: CSV dataset used for model training.
*   **Installation:**
    ```bash
    pip install streamlit joblib scikit-learn pandas numpy
    ```
*   **How to Run:**
    1.  Ensure you have `grade_model.pkl` and `sacler.pkl` generated by running the [grade_prediction.ipynb](./gradeprediction/grade_prediction.ipynb) notebook.
    2.  Start the Streamlit application:
        ```bash
        streamlit run gradeprediction/App.py
        ```

---

### 4. 🎯 Number Guessing Game
An interactive number guessing game that leverages Streamlit's `st.session_state` to implement state persistence and keep track of user scores/attempts.

*   **Directory:** [number_guessing_game](./number_guessing_game)
*   **Key Files:**
    *   [app.py](./number_guessing_game/app.py): Holds the state initialization, guessing logic, attempts count, success/error banners, and play again trigger.
*   **Installation:**
    ```bash
    pip install streamlit
    ```
*   **How to Run:**
    ```bash
    streamlit run number_guessing_game/app.py
    ```

---

### 5. 🍎 Kerala Nutrition Planner
An AI-powered dietitian assistant specializing in Kerala cuisine. It calculates the user's Basal Metabolic Rate (BMR) and Total Daily Energy Expenditure (TDEE) and then prompts Gemini to generate a healthy, traditional one-week meal plan (e.g., featuring Matta rice, Upma, Idly).

*   **Directory:** [nutrition_planner](./nutrition_planner)
*   **Key Files:**
    *   [app.py](./nutrition_planner/app.py): Calorie calculations and prompts.
*   **Configuration:**
    Open [app.py](./nutrition_planner/app.py) and configure your API key at line 6:
    ```python
    client = genai.Client(api_key="your_api_key")
    ```
*   **Installation:**
    ```bash
    pip install streamlit google-genai
    ```
*   **How to Run:**
    ```bash
    streamlit run nutrition_planner/app.py
    ```

---

### 6. 📄 ATS Resume Analyzer
An ATS compatibility analyzer. The application reads user-uploaded resume PDFs, extracts the text using `PyPDF2`, and utilizes `gemini-2.5-flash` to evaluate the resume against a user-provided job description.

*   **Directory:** [resume_analyzer](./resume_analyzer)
*   **Key Files:**
    *   [resume_analyzer.py](./resume_analyzer/resume_analyzer.py): Handles page config, PDF uploading, text parsing, and API feedback.
*   **Configuration:**
    Open [resume_analyzer.py](./resume_analyzer/resume_analyzer.py) and configure your API key at line 8:
    ```python
    api_key = "your_api_key"
    ```
*   **Installation:**
    ```bash
    pip install streamlit PyPDF2 google-genai
    ```
*   **How to Run:**
    ```bash
    streamlit run resume_analyzer/resume_analyzer.py
    ```

---

### 7. 🚀 Simple Gemini Application
A playground directory containing various ways to interact with Google Gemini models.

*   **Directory:** [simple_gemnini_app](./simple_gemnini_app)
*   **Key Files:**
    *   [gemini_app.py](./simple_gemnini_app/gemini_app.py): Simple Python CLI script using the `gemini-3.5-flash` model.
    *   [uiappv1.py](./simple_gemnini_app/uiappv1.py): Stateless chat application using Gemini 2.5 Flash.
    *   [uiapp_with_history.py](./simple_gemnini_app/uiapp_with_history.py): Stateful chatbot that retains session message history for context.
*   **Configuration:**
    Configure your Gemini API key in the respective files:
    *   In [gemini_app.py](./simple_gemnini_app/gemini_app.py) (Line 4)
    *   In [uiappv1.py](./simple_gemnini_app/uiappv1.py) (Line 5)
    *   In [uiapp_with_history.py](./simple_gemnini_app/uiapp_with_history.py) (Line 6)
*   **Installation:**
    ```bash
    pip install streamlit google-genai
    ```
*   **How to Run:**
    *   For CLI test:
        ```bash
        python simple_gemnini_app/gemini_app.py
        ```
    *   For UI tests:
        ```bash
        streamlit run simple_gemnini_app/uiappv1.py
        # OR
        streamlit run simple_gemnini_app/uiapp_with_history.py
        ```

---

### 8. 💻 Desktop GUI Utilities (Root Level)

These are standalone desktop applications built using Python's standard `tkinter` GUI framework.

#### A. 🧠 Mind Reader Game
An interactive mathematical magic game designed by Team MCA @ NCERC. The application guides the user to pick a 2-digit number, perform a basic calculation, and find the corresponding symbol. The app then automatically and dynamically reveals their secret symbol with pulsing animation effects and light confetti showers.

*   **File:** [Mind_reader.py](./Mind_reader.py)
*   **Installation:** No external Python dependencies required (uses built-in `tkinter`).
*   **How to Run:**
    ```bash
    python Mind_reader.py
    ```

---

#### B. 🎨 Custom QR Code Designer
An advanced QR code kiosk generator featuring a customizable dark UI. It allows users to write custom URLs or texts, generate QR codes with solid or gradient (horizontal, vertical, radial) styles, load custom logo embeds, toggle transparent backgrounds, adjust output sizes, and save locally using a file explorer.

*   **File:** [qr_designer_gui.py](./qr_designer_gui.py)
*   **Installation:**
    ```bash
    pip install pillow qrcode
    ```
*   **How to Run:**
    ```bash
    python qr_designer_gui.py
    ```

---

#### C. 🔒 Advanced Steganography Suite
An image steganography tool that encodes and hides password-secured text messages inside PNG, JPEG, or BMP images using Least Significant Bit (LSB) encoding. The hidden messages are encrypted via XOR operation using a key derived from SHA-256 hash of the password. Includes real-time progress updates and system activity logs.

*   **File:** [steg_tool.py](./steg_tool.py)
*   **Installation:**
    ```bash
    pip install pillow
    ```
*   **How to Run:**
    ```bash
    python steg_tool.py
    ```

---

### 9. 🏎️ Virtual Steering Wheel Controller
A webcam-based virtual steering wheel that tracks your hand positions to control any driving game that uses keyboard arrow keys. Supports steering, default acceleration, and closed-fist braking.

*   **Directory:** [virtual-steering-wheel-master](./virtual-steering-wheel-master)
*   **Key Files:**
    *   [steering_wheel.py](./virtual-steering-wheel-master/steering_wheel.py): The main controller script that captures webcam feeds, processes hand coordinates using MediaPipe, and simulates keyboard presses.
    *   [requirements.txt](./virtual-steering-wheel-master/requirements.txt): Lists dependencies and exact versions required.
*   **Installation:**
    ```bash
    pip install -r virtual-steering-wheel-master/requirements.txt
    ```
*   **How to Run:**
    ```bash
    python virtual-steering-wheel-master/steering_wheel.py
    ```

---

## 🔒 Security Best Practice: API Key Management
For safety, avoid hardcoding your API key directly in code that will be pushed to public repositories. Instead:
1.  **Environment Variables:** Set your key as an environment variable:
    *   **Windows Command Prompt:** `set GEMINI_API_KEY="your_api_key_here"`
    *   **PowerShell:** `$env:GEMINI_API_KEY="your_api_key_here"`
    *   **Linux/macOS:** `export GEMINI_API_KEY="your_api_key_here"`
2.  **Code Updates:** Modify the client initialization to pick up the key automatically:
    ```python
    import os
    from google import genai
    
    # Initializes using GEMINI_API_KEY env variable automatically
    client = genai.Client() 
    ```
