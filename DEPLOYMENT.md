# DeFiQuantAI Deployment Guide

This guide covers deployment options for the DeFiQuantAI platform.

## Quick Start

### Development Setup

1. **Clone and Setup**
   ```bash
   git clone <repository-url>
   cd defiquantai
   chmod +x scripts/setup.sh
   ./scripts/setup.sh
   ```

2. **Start Development Environment**
   ```bash
   docker-compose up -d
   ```

3. **Access Applications**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - MLflow: http://localhost:5000

4. **Login Credentials**
   - Username: `demo`
   - Password: `demo123`

## Production Deployment

### Prerequisites

- Docker & Docker Compose
- Node.js 18+
- Python 3.11+
- PostgreSQL 15+
- Redis 7+

### Environment Configuration

1. **Copy Environment File**
   ```bash
   cp .env.example .env
   ```

2. **Configure Environment Variables**
   ```bash
   # Database
   POSTGRES_HOST=your-db-host
   POSTGRES_DB=defiquantai_prod
   POSTGRES_USER=your-db-user
   POSTGRES_PASSWORD=your-secure-password

   # Redis
   REDIS_URL=redis://your-redis-host:6379

   # Security
   SECRET_KEY=your-very-secure-secret-key
   
   # APIs
   BINANCE_API_KEY=your-binance-api-key
   BINANCE_API_SECRET=your-binance-api-secret
   
   # Web3
   POLYGON_RPC_URL=https://polygon-mainnet.infura.io/v3/your-key
   PRIVATE_KEY=your-wallet-private-key
   ```

### Deployment Options

#### Option 1: Docker Compose (Recommended)

```bash
# Production deployment
docker-compose -f docker-compose.prod.yml up -d

# Or use deployment script
chmod +x scripts/deploy.sh
./scripts/deploy.sh production
```

#### Option 2: Kubernetes

1. **Create Namespace**
   ```bash
   kubectl create namespace defiquantai
   ```

2. **Deploy Services**
   ```bash
   kubectl apply -f k8s/
   ```

#### Option 3: Manual Deployment

1. **Backend**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   python init_db.py
   uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```

2. **Frontend**
   ```bash
   cd frontend
   npm install
   npm run build
   npm run preview
   ```

3. **Smart Contracts**
   ```bash
   cd contracts
   npm install
   npx hardhat compile
   npx hardhat run scripts/deploy.js --network polygon
   ```

## Smart Contract Deployment

### Testnet Deployment (Mumbai)

```bash
cd contracts
npx hardhat run scripts/deploy.js --network polygon_mumbai
```

### Mainnet Deployment (Polygon)

```bash
cd contracts
npx hardhat run scripts/deploy.js --network polygon
```

### Verify Contracts

```bash
npx hardhat verify --network polygon_mumbai DEPLOYED_CONTRACT_ADDRESS
```

## ML Model Deployment

### MLflow Setup

1. **Start MLflow Server**
   ```bash
   mlflow server --backend-store-uri postgresql://user:pass@host/db --default-artifact-root s3://your-bucket/mlflow --host 0.0.0.0
   ```

2. **Train and Deploy Models**
   ```bash
   cd ml/training
   python train_lstm.py
   python train_transformer.py
   ```

### Model Serving

Models are automatically served through the FastAPI backend. For high-performance inference, consider:

- **TensorFlow Serving**
- **TorchServe**
- **ONNX Runtime**

## Monitoring & Observability

### Health Checks

- Backend: `GET /health`
- Frontend: `GET /`
- Database: `pg_isready`
- Redis: `redis-cli ping`

### Logging

Logs are available via Docker:
```bash
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Metrics

- Application metrics via FastAPI
- Infrastructure metrics via Prometheus
- Custom business metrics via MLflow

## Security Considerations

### API Security

- Rate limiting configured in Nginx
- CORS properly configured
- JWT authentication for protected endpoints
- Input validation and sanitization

### Database Security

- Connection encryption (SSL)
- Regular backups
- Access control and user permissions
- Query parameterization to prevent SQL injection

### Smart Contract Security

- Audited contracts with OpenZeppelin
- Reentrancy protection
- Access control mechanisms
- Emergency pause functionality

### Infrastructure Security

- HTTPS/TLS encryption
- Security headers
- Regular security updates
- Network segmentation

## Backup & Recovery

### Database Backup

```bash
# Automated backup
docker-compose exec postgres pg_dump -U postgres defiquantai > backup.sql

# Restore
docker-compose exec -T postgres psql -U postgres defiquantai < backup.sql
```

### ML Model Backup

Models are automatically versioned in MLflow with artifact storage.

## Scaling

### Horizontal Scaling

- Multiple backend instances behind load balancer
- Redis cluster for session storage
- Database read replicas

### Vertical Scaling

- Increase container resources
- Optimize database queries
- ML model optimization

## Troubleshooting

### Common Issues

1. **Database Connection Issues**
   - Check connection string
   - Verify database is running
   - Check firewall settings

2. **API Rate Limiting**
   - Implement exponential backoff
   - Use API keys properly
   - Monitor rate limits

3. **ML Model Loading**
   - Check model file paths
   - Verify dependencies
   - Monitor memory usage

### Debug Commands

```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs -f [service-name]

# Execute commands in container
docker-compose exec backend bash
docker-compose exec postgres psql -U postgres defiquantai

# Test API endpoints
curl -X GET "http://localhost:8000/health"
curl -X GET "http://localhost:8000/api/market-data/BTCUSDT"
```

## Performance Optimization

### Backend Optimization

- Database query optimization
- Redis caching strategy
- Async/await patterns
- Connection pooling

### Frontend Optimization

- Code splitting
- Lazy loading
- Image optimization
- CDN usage

### ML Optimization

- Model quantization
- Batch inference
- GPU acceleration
- Model caching

## Support

For deployment issues:

1. Check logs first
2. Review configuration
3. Consult documentation
4. Create GitHub issue with details

## License

This deployment guide is part of the DeFiQuantAI project. See LICENSE file for details.