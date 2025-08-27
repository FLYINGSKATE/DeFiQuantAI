#!/bin/bash

# DeFiQuantAI Deployment Script
echo "🚀 Deploying DeFiQuantAI..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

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

# Configuration
ENVIRONMENT=${1:-staging}
DOCKER_REGISTRY=${DOCKER_REGISTRY:-"your-registry.com"}
IMAGE_TAG=${IMAGE_TAG:-"latest"}

print_status "Deploying to environment: $ENVIRONMENT"

# Build Docker images
build_images() {
    print_status "Building Docker images..."
    
    # Build backend image
    docker build -t $DOCKER_REGISTRY/defiquantai-backend:$IMAGE_TAG ./backend
    print_success "Built backend image"
    
    # Build frontend image
    docker build -t $DOCKER_REGISTRY/defiquantai-frontend:$IMAGE_TAG ./frontend
    print_success "Built frontend image"
}

# Push images to registry
push_images() {
    print_status "Pushing images to registry..."
    
    docker push $DOCKER_REGISTRY/defiquantai-backend:$IMAGE_TAG
    docker push $DOCKER_REGISTRY/defiquantai-frontend:$IMAGE_TAG
    
    print_success "Images pushed to registry"
}

# Deploy smart contracts
deploy_contracts() {
    print_status "Deploying smart contracts..."
    
    cd contracts
    
    if [ "$ENVIRONMENT" = "production" ]; then
        npx hardhat run scripts/deploy.js --network polygon
    else
        npx hardhat run scripts/deploy.js --network polygon_mumbai
    fi
    
    print_success "Smart contracts deployed"
    cd ..
}

# Deploy to Kubernetes (if available)
deploy_k8s() {
    if command -v kubectl &> /dev/null; then
        print_status "Deploying to Kubernetes..."
        
        # Apply Kubernetes manifests
        kubectl apply -f k8s/namespace.yaml
        kubectl apply -f k8s/configmap.yaml
        kubectl apply -f k8s/secrets.yaml
        kubectl apply -f k8s/postgres.yaml
        kubectl apply -f k8s/redis.yaml
        kubectl apply -f k8s/backend.yaml
        kubectl apply -f k8s/frontend.yaml
        kubectl apply -f k8s/ingress.yaml
        
        print_success "Deployed to Kubernetes"
    else
        print_warning "kubectl not found, skipping Kubernetes deployment"
    fi
}

# Deploy with Docker Compose
deploy_compose() {
    print_status "Deploying with Docker Compose..."
    
    # Use production compose file
    if [ "$ENVIRONMENT" = "production" ]; then
        docker-compose -f docker-compose.prod.yml up -d
    else
        docker-compose up -d
    fi
    
    print_success "Deployed with Docker Compose"
}

# Run database migrations
run_migrations() {
    print_status "Running database migrations..."
    
    # Wait for database to be ready
    sleep 10
    
    # Run migrations
    docker-compose exec backend python init_db.py
    
    print_success "Database migrations completed"
}

# Health check
health_check() {
    print_status "Performing health check..."
    
    # Check backend health
    for i in {1..30}; do
        if curl -f http://localhost:8000/health > /dev/null 2>&1; then
            print_success "Backend is healthy"
            break
        fi
        
        if [ $i -eq 30 ]; then
            print_error "Backend health check failed"
            exit 1
        fi
        
        sleep 2
    done
    
    # Check frontend
    for i in {1..30}; do
        if curl -f http://localhost:3000 > /dev/null 2>&1; then
            print_success "Frontend is healthy"
            break
        fi
        
        if [ $i -eq 30 ]; then
            print_error "Frontend health check failed"
            exit 1
        fi
        
        sleep 2
    done
}

# Main deployment function
main() {
    echo "🎯 DeFiQuantAI Deployment"
    echo "========================"
    echo "Environment: $ENVIRONMENT"
    echo "Registry: $DOCKER_REGISTRY"
    echo "Tag: $IMAGE_TAG"
    echo
    
    # Build and push images
    build_images
    
    if [ "$ENVIRONMENT" != "local" ]; then
        push_images
    fi
    
    # Deploy smart contracts
    deploy_contracts
    
    # Deploy application
    if command -v kubectl &> /dev/null && [ -d "k8s" ]; then
        deploy_k8s
    else
        deploy_compose
    fi
    
    # Run migrations
    run_migrations
    
    # Health check
    health_check
    
    print_success "🎉 Deployment completed successfully!"
    echo
    echo "📊 Application URLs:"
    if [ "$ENVIRONMENT" = "production" ]; then
        echo "  🌐 Frontend: https://app.defiquantai.com"
        echo "  🔧 Backend: https://api.defiquantai.com"
        echo "  📚 API Docs: https://api.defiquantai.com/docs"
    else
        echo "  🌐 Frontend: http://localhost:3000"
        echo "  🔧 Backend: http://localhost:8000"
        echo "  📚 API Docs: http://localhost:8000/docs"
        echo "  🧪 MLflow: http://localhost:5000"
    fi
    echo
    echo "🔍 Monitoring:"
    echo "  - Check logs: docker-compose logs -f"
    echo "  - Monitor health: curl http://localhost:8000/health"
    echo
}

# Run main function
main "$@"