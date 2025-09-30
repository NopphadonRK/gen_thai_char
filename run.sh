#!/bin/bash
# Thai License Plate Dataset Generator - Helper Scripts

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_header() {
    echo -e "${BLUE}=== $1 ===${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Function to check requirements
check_requirements() {
    print_header "Checking Requirements"
    
    # Check Python
    if command -v python3 &> /dev/null; then
        python_version=$(python3 --version)
        print_success "Python found: $python_version"
    else
        print_error "Python 3 not found"
        exit 1
    fi
    
    # Check font file
    if [ -f "ThangLuang.ttf" ]; then
        print_success "Font file found: ThangLuang.ttf"
    else
        print_error "Font file not found: ThangLuang.ttf"
        echo "Please ensure the Thai font file is in the current directory"
        exit 1
    fi
    
    # Check if pip packages are installed
    if python3 -c "import PIL, cv2, numpy" &> /dev/null; then
        print_success "Required packages installed"
    else
        print_warning "Some packages may be missing"
        echo "Run: ./run.sh install"
    fi
}

# Function to create virtual environment
create_venv() {
    print_header "Creating Virtual Environment"
    
    if [ -d "venv" ]; then
        print_warning "Virtual environment already exists"
        read -p "Remove existing venv and create new one? (y/N): " choice
        if [[ $choice == "y" || $choice == "Y" ]]; then
            rm -rf venv
            print_success "Removed existing virtual environment"
        else
            echo "Using existing virtual environment"
            return 0
        fi
    fi
    
    python3 -m venv venv
    print_success "Virtual environment created in ./venv"
    
    echo ""
    print_warning "To activate the virtual environment:"
    echo "source venv/bin/activate"
    echo ""
    print_warning "To install dependencies after activation:"
    echo "./run.sh install"
    echo ""
    print_warning "To deactivate when done:"
    echo "deactivate"
}

# Function to activate virtual environment and run command
run_with_venv() {
    if [ -d "venv" ]; then
        print_header "Running with Virtual Environment"
        source venv/bin/activate
        "$@"
        deactivate
    else
        print_error "Virtual environment not found. Run: ./run.sh venv"
        exit 1
    fi
}
install_deps() {
    print_header "Installing Dependencies"
    
    if [ ! -f "requirements.txt" ]; then
        print_error "requirements.txt not found"
        exit 1
    fi
    
    # Check if we're in a virtual environment
    if [[ "$VIRTUAL_ENV" != "" ]]; then
        print_success "Virtual environment detected: $VIRTUAL_ENV"
        pip install -r requirements.txt
        print_success "Dependencies installed in virtual environment"
    else
        print_warning "No virtual environment detected"
        echo "Choose installation method:"
        echo "1) Create and use virtual environment (recommended)"
        echo "2) Install with --user flag"
        echo "3) Install with --break-system-packages (not recommended)"
        echo "4) Cancel"
        
        read -p "Enter choice [1-4]: " choice
        
        case $choice in
            1)
                print_header "Creating Virtual Environment"
                python3 -m venv venv
                print_success "Virtual environment created in ./venv"
                
                echo ""
                print_warning "To activate the virtual environment, run:"
                echo "source venv/bin/activate"
                echo ""
                echo "Then run this script again: ./run.sh install"
                ;;
            2)
                pip3 install --user -r requirements.txt
                print_success "Dependencies installed with --user flag"
                ;;
            3)
                pip3 install --break-system-packages -r requirements.txt
                print_warning "Dependencies installed with --break-system-packages"
                ;;
            4)
                echo "Installation cancelled"
                ;;
            *)
                print_error "Invalid choice"
                exit 1
                ;;
        esac
    fi
}

# Function to run test
run_test() {
    print_header "Running Test"
    python3 test_generation.py
}

# Function to generate small dataset
generate_small() {
    print_header "Generating Small Dataset (1000 images)"
    python3 generate_dataset.py --num_images 1000 --output dataset_small
    print_success "Small dataset generated in dataset_small/"
}

# Function to generate full dataset
generate_full() {
    print_header "Generating Full Dataset (10000 images)"
    python3 generate_dataset.py --num_images 10000 --output dataset
    print_success "Full dataset generated in dataset/"
}

# Function to prepare training data
prepare_training() {
    print_header "Preparing Training Data"
    
    if [ -d "dataset" ]; then
        python3 prepare_training.py --dataset_dir dataset
        print_success "Training data prepared"
    else
        print_error "Dataset directory not found. Run generate first."
        exit 1
    fi
}

# Function to show preview
show_preview() {
    print_header "Showing Dataset Preview"
    
    if [ -d "dataset" ]; then
        python3 preview_dataset.py --dataset_dir dataset --stats
    elif [ -d "dataset_small" ]; then
        python3 preview_dataset.py --dataset_dir dataset_small --stats
    else
        print_error "No dataset found. Run generate first."
        exit 1
    fi
}

# Function to run interactive generation
run_interactive() {
    print_header "Interactive Dataset Generation"
    python3 quick_start.py
}

# Function to clean up
cleanup() {
    print_header "Cleaning Up"
    
    echo "Select what to clean:"
    echo "1) Test datasets (test_dataset)"
    echo "2) Small dataset (dataset_small)"
    echo "3) Full dataset (dataset)"
    echo "4) All datasets"
    echo "5) Cancel"
    
    read -p "Enter choice [1-5]: " choice
    
    case $choice in
        1)
            rm -rf test_dataset
            print_success "Test dataset cleaned"
            ;;
        2)
            rm -rf dataset_small
            print_success "Small dataset cleaned"
            ;;
        3)
            rm -rf dataset
            print_success "Full dataset cleaned"
            ;;
        4)
            rm -rf test_dataset dataset_small dataset
            print_success "All datasets cleaned"
            ;;
        5)
            echo "Cancelled"
            ;;
        *)
            print_error "Invalid choice"
            ;;
    esac
}

# Function to show help
show_help() {
    echo "Thai License Plate Dataset Generator"
    echo ""
    echo "Usage: $0 [command]"
    echo ""
    echo "Setup Commands:"
    echo "  check      - Check requirements and setup"
    echo "  venv       - Create virtual environment"
    echo "  install    - Install Python dependencies"
    echo ""
    echo "Generation Commands:"
    echo "  test       - Run basic functionality test"
    echo "  interactive - Run interactive dataset generation"
    echo "  small      - Generate small dataset (1000 images)"
    echo "  full       - Generate full dataset (10000 images)"
    echo ""
    echo "Training Commands:"
    echo "  prepare    - Prepare data for Tesseract training"
    echo "  preview    - Show dataset statistics and preview"
    echo ""
    echo "Utility Commands:"
    echo "  clean      - Clean up generated datasets"
    echo "  help       - Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 venv             # Create virtual environment"
    echo "  source venv/bin/activate  # Activate virtual environment"
    echo "  $0 install          # Install dependencies"
    echo "  $0 test             # Test basic functionality"
    echo "  $0 small            # Generate small dataset"
    echo ""
    echo "Note: If you get 'externally-managed-environment' error:"
    echo "1. Run: $0 venv"
    echo "2. Run: source venv/bin/activate"
    echo "3. Run: $0 install"
}

# Main script logic
case "${1:-help}" in
    check)
        check_requirements
        ;;
    venv)
        create_venv
        ;;
    install)
        install_deps
        ;;
    test)
        check_requirements
        run_test
        ;;
    interactive)
        check_requirements
        run_interactive
        ;;
    small)
        check_requirements
        generate_small
        ;;
    full)
        check_requirements
        generate_full
        ;;
    prepare)
        check_requirements
        prepare_training
        ;;
    preview)
        show_preview
        ;;
    clean)
        cleanup
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        print_error "Unknown command: $1"
        echo ""
        show_help
        exit 1
        ;;
esac
