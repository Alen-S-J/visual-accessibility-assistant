"""
Setup script for Visual Accessibility Assistant backend
"""

import os
import subprocess
import sys

def check_python_version():
    """Check if Python version is 3.8+"""
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✓ Python version: {sys.version.split()[0]}")
    return True

def create_virtual_env():
    """Create virtual environment if it doesn't exist"""
    if os.path.exists('venv'):
        print("✓ Virtual environment already exists")
        return True
    
    print("Creating virtual environment...")
    try:
        subprocess.run([sys.executable, '-m', 'venv', 'venv'], check=True)
        print("✓ Virtual environment created")
        return True
    except subprocess.CalledProcessError:
        print("✗ Failed to create virtual environment")
        return False

def install_dependencies():
    """Install Python dependencies"""
    print("Installing dependencies...")
    
    # Determine pip command based on OS
    if os.name == 'nt':  # Windows
        pip_cmd = os.path.join('venv', 'Scripts', 'pip')
    else:  # Unix/Mac
        pip_cmd = os.path.join('venv', 'bin', 'pip')
    
    try:
        subprocess.run([pip_cmd, 'install', '-r', 'requirements.txt'], check=True)
        print("✓ Dependencies installed")
        return True
    except subprocess.CalledProcessError:
        print("✗ Failed to install dependencies")
        return False

def create_env_file():
    """Create .env file from .env.example if it doesn't exist"""
    if os.path.exists('.env'):
        print("✓ .env file already exists")
        return True
    
    if os.path.exists('.env.example'):
        try:
            with open('.env.example', 'r') as f:
                content = f.read()
            with open('.env', 'w') as f:
                f.write(content)
            print("✓ .env file created from .env.example")
            print("  Please edit .env and add your API keys if needed")
            return True
        except Exception as e:
            print(f"✗ Failed to create .env file: {e}")
            return False
    else:
        print("⚠ .env.example not found, skipping .env creation")
        return True

def main():
    """Main setup function"""
    print("=" * 50)
    print("Visual Accessibility Assistant - Backend Setup")
    print("=" * 50)
    print()
    
    if not check_python_version():
        sys.exit(1)
    
    if not create_virtual_env():
        sys.exit(1)
    
    if not install_dependencies():
        sys.exit(1)
    
    if not create_env_file():
        sys.exit(1)
    
    print()
    print("=" * 50)
    print("Setup complete!")
    print("=" * 50)
    print()
    print("Next steps:")
    print("1. Activate the virtual environment:")
    if os.name == 'nt':
        print("   venv\\Scripts\\activate")
    else:
        print("   source venv/bin/activate")
    print()
    print("2. Edit .env file and add your API keys (optional)")
    print()
    print("3. Start the server:")
    print("   python app.py")
    print()

if __name__ == '__main__':
    main()

