# Installation Guide — Windows 10 / 11

## 1. Prerequisites
- Python 3.10+ installed with "Add Python to PATH" checked.
- Git for Windows installed.

## 2. Installation Steps

```bat
git clone https://github.com/leandrolopes/aegis-hyperion.git
cd aegis-hyperion

python -m venv venv
call venv\Scripts\activate

pip install -r requirements.txt

python main.py --setup

python -m unittest discover -s tests -p "test_*.py" -v
```
