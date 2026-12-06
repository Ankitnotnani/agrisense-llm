@echo off
echo === AgriSense-LLM one-time setup ===
echo.
echo [1/2] Installing Python packages...
pip install -r requirements.txt
echo.
echo [2/2] Installing frontend packages...
cd frontend
npm install
cd ..
echo.
echo Done. Now run start-backend.bat and start-frontend.bat
pause
