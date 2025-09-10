@echo off
echo 🏥 VR Medical Training Project Setup
echo ======================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8+ first.
    pause
    exit /b 1
)

echo ✅ Python found

REM Create virtual environment
echo 📦 Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo ⬆️ Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo 📥 Installing requirements...
pip install -r requirements.txt

echo.
echo ✅ Setup complete!
echo.
echo 🚀 Next steps:
echo 1. Activate the virtual environment:
echo    venv\Scripts\activate.bat
echo 2. Train the model:
echo    python train.py
echo 3. Start chatting:
echo    python generate.py
echo.
echo 📚 Read README.md for detailed instructions
pause
