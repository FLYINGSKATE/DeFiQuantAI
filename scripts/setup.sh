#!/bin/bash

# DeFiQuantAI Setup Script
echo "🚀 Setting up DeFiQuantAI development environment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if required tools are installed
check_requirements() {
    print_status "Checking requirements..."
    
    # Check Node.js
    if ! command -v node &> /dev/null; then
        print_error "Node.js is not installed. Please install Node.js 18+ from https://nodejs.org/"
        exit 1
    fi
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed. Please install Python 3.11+ from https://python.org/"
        exit 1
    fi
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        print_warning "Docker is not installed. Some features may not work without Docker."
    fi
    
    # Check Git
    if ! command -v git &> /dev/null; then
        print_error "Git is not installed. Please install Git from https://git-scm.com/"
        exit 1
    fi
    
    print_success "All requirements satisfied!"
}

# Setup environment variables
setup_env() {
    print_status "Setting up environment variables..."
    
    if [ ! -f .env ]; then
        cp .env.example .env
        print_success "Created .env file from .env.example"
        print_warning "Please edit .env file with your configuration"
    else
        print_warning ".env file already exists"
    fi
}

# Setup backend
setup_backend() {
    print_status "Setting up backend..."
    
    cd backend
    
    # Create virtual environment
    if [ ! -d "venv" ]; then
        python3 -m venv venv
        print_success "Created Python virtual environment"
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Install dependencies
    pip install -r requirements.txt
    print_success "Installed Python dependencies"
    
    cd ..
}

# Setup frontend
setup_frontend() {
    print_status "Setting up frontend..."
    
    cd frontend
    
    # Install dependencies
    npm install
    print_success "Installed Node.js dependencies"
    
    cd ..
}

# Setup smart contracts
setup_contracts() {
    print_status "Setting up smart contracts..."
    
    cd contracts
    
    # Install dependencies
    npm install
    print_success "Installed contract dependencies"
    
    # Compile contracts
    npx hardhat compile
    print_success "Compiled smart contracts"
    
    cd ..
}

# Setup ML environment
setup_ml() {
    print_status "Setting up ML environment..."
    
    # Create ML directories if they don't exist
    mkdir -p ml/models
    mkdir -p ml/data
    mkdir -p ml/mlflow
    
    print_success "Created ML directories"
}

# Setup database
setup_database() {
    print_status "Setting up database..."
    
    # Check if Docker is available
    if command -v docker &> /dev/null; then
        # Start database services
        docker-compose up -d postgres redis
        print_success "Started database services with Docker"
        
        # Wait for database to be ready
        print_status "Waiting for database to be ready..."
        sleep 10
        
        # Initialize database
        cd backend
        source venv/bin/activate
        python init_db.py
        print_success "Initialized database with sample data"
        cd ..
    else
        print_warning "Docker not available. Please set up PostgreSQL and Redis manually."
        print_warning "Then run: cd backend && python init_db.py"
    fi
}

# Run tests
run_tests() {
    print_status "Running tests..."
    
    # Backend tests
    print_status "Running backend tests..."
    cd backend
    source venv/bin/activate
    python -m pytest tests/ -v
    cd ..
    
    # Contract tests
    print_status "Running contract tests..."
    cd contracts
    npx hardhat test
    cd ..
    
    # Frontend tests (if available)
    if [ -f "frontend/package.json" ] && grep -q "test" frontend/package.json; then
        print_status "Running frontend tests..."
        cd frontend
        npm test -- --watchAll=false
        cd ..
    fi
    
    print_success "All tests completed!"
}

# Start development servers
start_dev_servers() {
    print_status "Starting development servers..."
    
    # Start all services with Docker Compose
    if command -v docker &> /dev/null; then
        docker-compose up -d
        print_success "Started all services with Docker Compose"
        
        print_status "Services running at:"
        echo "  🌐 Frontend: http://localhost:3000"
        echo "  🔧 Backend API: http://localhost:8000"
        echo "  📊 API Docs: http://localhost:8000/docs"
        echo "  🧪 MLflow: http://localhost:5000"
        echo "  🗄️  PostgreSQL: localhost:5432"
        echo "  🔴 Redis: localhost:6379"
    else
        print_warning "Docker not available. Please start services manually:"
        echo "  Backend: cd backend && source venv/bin/activate && uvicorn app.main:app --reload"
        echo "  Frontend: cd frontend && npm run dev"
    fi
}

# Main setup function
main() {
    echo "🎯 DeFiQuantAI - Decentralized Finance Quantitative Trading Platform"
    echo "=================================================================="
    
    check_requirements
    setup_env
    setup_backend
    setup_frontend
    setup_contracts
    setup_ml
    setup_database
    
    # Ask if user wants to run tests
    read -p "Do you want to run tests? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        run_tests
    fi
    
    # Ask if user wants to start dev servers
    read -p "Do you want to start development servers? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        start_dev_servers
    fi
    
    echo
    print_success "🎉 DeFiQuantAI setup completed!"
    echo
    echo "📚 Next steps:"
    echo "  1. Edit .env file with your configuration"
    echo "  2. Start development: docker-compose up -d"
    echo "  3. Access frontend: http://localhost:3000"
    echo "  4. Login with demo/demo123"
    echo
    echo "📖 Documentation:"
    echo "  - API Docs: http://localhost:8000/docs"
    echo "  - README.md for detailed instructions"
    echo
    echo "🆘 Need help? Check the README.md or create an issue on GitHub"
}

# Run main function
main "$@"