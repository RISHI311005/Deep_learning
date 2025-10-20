@echo off
echo 🚀 Starting AI Story Creator Backend...
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000