@echo off
setlocal

cd /d "%~dp0backend"

if not exist venv (
    echo Creating backend virtual environment...
    python -m venv venv
)

echo Activating backend virtual environment...
call venv\Scripts\activate.bat

echo Installing backend requirements...
python -m pip install -r requirements.txt

echo Running migrations...
python manage.py migrate

echo Starting Django backend on http://localhost:8000
python manage.py runserver
