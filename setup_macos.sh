#!/bin/bash
# Government of India VR Medical Training Initiative  
# macOS Setup Script for Apple Silicon (M2 MacBook Air)

set -e

echo "🇮🇳 Government of India VR Medical Training - macOS Setup"
echo "💻 Optimized for MacBook Air M2 (Apple Silicon)"
echo "=================================================="

# Colors for better output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

log_info "Starting macOS setup for Apple Silicon..."

# 1. Check macOS version and architecture
log_info "Checking system compatibility..."

if [[ $(uname -s) != "Darwin" ]]; then
    log_error "This script is for macOS only"
    exit 1
fi

ARCH=$(uname -m)
if [[ $ARCH == "arm64" ]]; then
    log_success "Apple Silicon (M1/M2) detected - optimizing for ARM64"
    export ARCHFLAGS="-arch arm64"
else
    log_warning "Intel Mac detected - some optimizations may not apply"
fi

MACOS_VERSION=$(sw_vers -productVersion)
log_success "macOS $MACOS_VERSION on $ARCH architecture"

# 2. Check and install Homebrew
log_info "Checking Homebrew installation..."

if ! command -v brew &> /dev/null; then
    log_info "Installing Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    
    # Add Homebrew to PATH for Apple Silicon
    if [[ $ARCH == "arm64" ]]; then
        echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
        eval "$(/opt/homebrew/bin/brew shellenv)"
    fi
else
    log_success "Homebrew already installed"
fi

# 3. Install system dependencies
log_info "Installing system dependencies..."
brew update
brew install python@3.11 git cmake wget curl portaudio

log_success "System dependencies installed"

# 4. Setup Python virtual environment
log_info "Creating Python virtual environment..."

# Use Homebrew Python for better compatibility
if [[ $ARCH == "arm64" ]]; then
    PYTHON_PATH="/opt/homebrew/bin/python3.11"
else
    PYTHON_PATH="/usr/local/bin/python3.11"
fi

if [ ! -f "$PYTHON_PATH" ]; then
    PYTHON_PATH=$(which python3)
fi

log_info "Using Python: $PYTHON_PATH"

if [ -d "venv" ]; then
    log_warning "Virtual environment exists - removing old one"
    rm -rf venv
fi

$PYTHON_PATH -m venv venv
source venv/bin/activate

log_success "Virtual environment created"

# 5. Install Python dependencies (macOS optimized)
log_info "Installing Python packages (this may take a few minutes)..."

# Upgrade pip first
pip install --upgrade pip wheel setuptools

# Install core dependencies
log_info "Installing basic dependencies..."
pip install numpy pandas tqdm pyyaml python-dotenv

log_info "Installing web framework..."
pip install fastapi uvicorn websockets

log_info "Installing ML libraries (macOS optimized)..."

# For Apple Silicon, use specific PyTorch version
if [[ $ARCH == "arm64" ]]; then
    log_info "Installing PyTorch for Apple Silicon (MPS support)..."
    pip install torch torchvision torchaudio
else
    log_info "Installing PyTorch for Intel Mac..."
    pip install torch torchvision torchaudio
fi

# Try to install transformers and related packages
log_info "Installing Transformers and related packages..."
pip install transformers tokenizers sentencepiece

# Optional ML packages (may fail, but not critical for demo)
log_info "Installing optional ML packages..."
pip install datasets || log_warning "datasets installation failed (not critical for demo)"
pip install peft || log_warning "peft installation failed (not critical for demo)" 
pip install accelerate || log_warning "accelerate installation failed (not critical for demo)"

# Voice synthesis for macOS
log_info "Installing voice synthesis..."
pip install pyttsx3 pygame

log_success "Python packages installed"

# 6. Install Ollama for macOS (optional)
log_info "Installing Ollama for macOS..."

if ! command -v ollama &> /dev/null; then
    log_info "Downloading and installing Ollama..."
    curl -fsSL https://ollama.ai/install.sh | sh || log_warning "Ollama installation failed (optional)"
else
    log_success "Ollama already installed"
fi

# 7. Create project files if they don't exist
log_info "Creating project structure..."

mkdir -p data src/training src/inference demo

# Create basic conversation data
cat > data/conversations.json << 'EOF'
[
  {
    "persona": "Calm Cooperative Patient",
    "persona_id": "calm_cooperative",
    "conversation": [
      {"speaker": "Doctor", "text": "Namaste. What brings you in today?", "hindi": "नमस्ते। आज आप यहाँ क्यों आए हैं?"},
      {"speaker": "Patient", "text": "Namaste Doctor. I've had a persistent cough for about a week now.", "hindi": "नमस्ते डॉक्टर। मुझे एक हफ्ते से लगातार खांसी है।"},
      {"speaker": "Doctor", "text": "I see. Is it a dry cough or are you bringing anything up?"},
      {"speaker": "Patient", "text": "It's mostly dry, especially at night. Sometimes I feel a scratchy throat."},
      {"speaker": "Doctor", "text": "Any fever, body aches, or breathing difficulty?"},
      {"speaker": "Patient", "text": "No fever, Doctor. Just mild discomfort. I can breathe normally during the day."}
    ]
  },
  {
    "persona": "Anxious Patient",
    "persona_id": "anxious_worried",
    "conversation": [
      {"speaker": "Doctor", "text": "Good morning. How can I help you today?"},
      {"speaker": "Patient", "text": "डॉक्टर साहब, मैं बहुत डरा हुआ हूं! I have this cough and I read online it could be serious!"},
      {"speaker": "Doctor", "text": "Let's not worry about worst case scenarios. How long have you had this cough?"},
      {"speaker": "Patient", "text": "Five days, but it feels like forever! What if it's getting worse? Should I be worried?"},
      {"speaker": "Doctor", "text": "I understand your concern. Let's examine you first and then decide on next steps."},
      {"speaker": "Patient", "text": "Please be thorough, Doctor. I'm so worried I might have something serious."}
    ]
  },
  {
    "persona": "Shy Reserved Patient",
    "persona_id": "shy_reserved",
    "conversation": [
      {"speaker": "Doctor", "text": "Please sit comfortably. What's bothering you?"},
      {"speaker": "Patient", "text": "सर... बस... थोड़ी खांसी है। कोई बड़ी बात नहीं है शायद।"},
      {"speaker": "Doctor", "text": "Okay. How long have you had this cough?"},
      {"speaker": "Patient", "text": "Few days... maybe a week. I'm not sure exactly."},
      {"speaker": "Doctor", "text": "Is it worse at any particular time?"},
      {"speaker": "Patient", "text": "Night time... (speaks softly)"},
      {"speaker": "Doctor", "text": "It's okay, you can tell me. Any difficulty in breathing?"},
      {"speaker": "Patient", "text": "No, Doctor. Sorry for troubling you with small problem."}
    ]
  }
]
EOF

# Create basic VR interface
cat > src/inference/vr_interface.py << 'EOF'
#!/usr/bin/env python3
"""
Government of India VR Medical Training Initiative
VR Interface for Medical Education
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Government of India VR Medical Training")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "Government of India VR Medical Training",
        "version": "1.0.0"
    }

@app.post("/chat")
async def chat_with_patient(message: dict):
    """Basic chat endpoint for demo."""
    doctor_input = message.get("text", "")
    
    # Simple demo responses
    if "anxious" in message.get("persona", "").lower():
        response = f"डॉक्टर साहब, I'm very worried about what you asked: '{doctor_input}'. Is it serious?"
    elif "shy" in message.get("persona", "").lower():
        response = f"Um... about '{doctor_input}'... I'm not sure, Doctor."
    else:
        response = f"Thank you for asking about '{doctor_input}', Doctor. I'm happy to help."
    
    return {"response": response, "persona": message.get("persona", "Patient")}

if __name__ == "__main__":
    import uvicorn
    print("🎮 Starting VR Interface at http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
EOF

log_success "Project structure created"

# 8. Create launch scripts
log_info "Creating launch scripts..."

cat > launch_demo.sh << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"
source venv/bin/activate
echo "🎬 Starting Government VR Medical Training Demo..."
python demo_quick.py
EOF

cat > launch_vr_server.sh << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"
source venv/bin/activate
echo "🎮 Starting VR Interface Server..."
echo "🌐 Server will be available at: http://localhost:8000"
python src/inference/vr_interface.py
EOF

chmod +x launch_demo.sh launch_vr_server.sh

log_success "Launch scripts created"

echo ""
echo "🎉 MACOS SETUP COMPLETED SUCCESSFULLY!"
echo "====================================="
echo ""
echo "🚀 Next Steps:"
echo "1. 🧪 Test: python test_macos.py"
echo "2. 🎬 Demo: ./launch_demo.sh"
echo "3. 🎮 VR API: ./launch_vr_server.sh"
echo ""
echo "🍎 macOS Optimizations Applied:"
if [[ $ARCH == "arm64" ]]; then
    echo "   ✅ Apple Silicon MPS acceleration"
    echo "   ✅ ARM64 native packages"
fi
echo "   ✅ Homebrew system dependencies"
echo "   ✅ macOS-native voice synthesis"
echo ""
echo "💻 Ready for testing on MacBook Air M2!"
log_success "Setup complete - ready for government demo!"
