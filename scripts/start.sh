#!/bin/bash

echo "================================="
echo " Currency Exchange API"
echo "================================="

if [ ! -d "../venv" ]; then
    echo "Virtual environment not found!"
    exit 1
fi

echo "Activating virtual environment..."
source ../venv/bin/activate

echo "Installing dependencies..."
pip install -r ../requirements.txt

echo "Starting server..."
python -m uvicorn app.main:app --reload