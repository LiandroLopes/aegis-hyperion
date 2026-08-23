# Installation Guide — Linux (Ubuntu / Linux Mint / Debian)

## 1. Prerequisites
- Python 3.10 or higher
- Git
- Python venv package (`python3-venv`)

## 2. Installation Steps

```bash
# Update package repositories and install prerequisites
sudo apt update && sudo apt install -y python3-pip python3-venv git

# Clone the repository
git clone https://github.com/leandrolopes/aegis-hyperion.git
cd aegis-hyperion

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run initial setup wizard
python3 main.py --setup

# Run unit tests to verify installation
python3 -m unittest discover -s tests -p "test_*.py" -v
```
