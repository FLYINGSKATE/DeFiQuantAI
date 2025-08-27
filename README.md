# 🚀 DeFiQuantAI

> **A comprehensive decentralized finance quantitative trading platform combining AI/ML predictions, quantitative finance models, and Web3 integration.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Node.js 18+](https://img.shields.io/badge/node.js-18+-green.svg)](https://nodejs.org/)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)

## ✨ Features

### 🤖 AI-Powered Trading
- **LSTM Neural Networks** for price prediction
- **Transformer Models** for advanced pattern recognition
- **Reinforcement Learning** agents for automated trading
- **Real-time sentiment analysis** from multiple sources

### 📊 Quantitative Finance
- **Strategy backtesting** with comprehensive metrics
- **Portfolio optimization** using Modern Portfolio Theory
- **Risk management** with VaR and stress testing
- **Performance analytics** with Sharpe ratio, drawdown analysis

### 🌐 Web3 Integration
- **Smart contract staking** for strategy performance
- **On-chain strategy results** recording
- **Decentralized governance** for strategy approval
- **Multi-chain support** (Polygon, Ethereum)

### 📈 Market Data & Analytics
- **Real-time price feeds** from multiple exchanges
- **Technical indicators** and chart analysis
- **Multi-timeframe analysis** (1m to 1d)
- **Volume and liquidity metrics**

### 🔧 MLOps & Infrastructure
- **Automated model retraining** with GitHub Actions
- **Model versioning** and experiment tracking with MLflow
- **Containerized deployment** with Docker
- **Scalable architecture** with microservices

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Frontend│    │  FastAPI Backend│    │  Smart Contracts│
│                 │    │                 │    │                 │
│ • Market Data   │◄──►│ • REST APIs     │◄──►│ • Strategy      │
│ • AI Predictions│    │ • WebSocket     │    │   Staking       │
│ • Portfolio     │    │ • Authentication│    │ • Governance    │
│ • Trading UI    │    │ • Rate Limiting │    │ • Rewards       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │              ┌─────────────────┐              │
         │              │   Data Layer    │              │
         │              │                 │              │
         └──────────────►│ • PostgreSQL    │◄─────────────┘
                        │ • Redis Cache   │
                        │ • MLflow        │
                        └─────────────────┘
                                 │
                        ┌─────────────────┐
                        │   ML Pipeline   │
                        │                 │
                        │ • LSTM Models   │
                        │ • Transformers  │
                        │ • RL Agents     │
                        │ • Auto Training │
                        └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- **Docker & Docker Compose** (recommended)
- **Node.js 18+** and **Python 3.11+** (for local development)
- **Git** for version control

### 1. Clone & Setup
```bash
git clone https://github.com/your-username/defiquantai.git
cd defiquantai

# Copy environment configuration
cp .env.example .env
# Edit .env with your settings
```

### 2. One-Command Setup (Linux/macOS)
```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
```

### 3. Manual Setup (Windows/Alternative)
```bash
# Start infrastructure
docker-compose up -d postgres redis

# Setup backend
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python init_db.py
cd ..

# Setup frontend
cd frontend
npm install
cd ..

# Setup contracts
cd contracts
npm install
npx hardhat compile
cd ..

# Start all services
docker-compose up -d
```

### 4. Access Applications
- 🌐 **Frontend**: http://localhost:3000
- 🔧 **Backend API**: http://localhost:8000
- 📚 **API Documentation**: http://localhost:8000/docs
- 🧪 **MLflow**: http://localhost:5000
- 📊 **Database**: localhost:5432 (PostgreSQL)
- 🔴 **Cache**: localhost:6379 (Redis)

### 5. Login
- **Username**: `demo`
- **Password**: `demo123`

## 📁 Project Structure

```
defiquantai/
├── 🎨 frontend/                 # React + TypeScript + Vite
│   ├── src/
│   │   ├── components/          # Reusable UI components
│   │   ├── pages/              # Application pages
│   │   ├── hooks/              # Custom React hooks
│   │   ├── utils/              # Utility functions
│   │   └── types/              # TypeScript definitions
│   ├── public/                 # Static assets
│   └── package.json
│
├── ⚙️ backend/                  # FastAPI + Python
│   ├── app/
│   │   ├── api/routes/         # API endpoints
│   │   ├── models/             # Database models
│   │   ├── services/           # Business logic
│   │   ├── core/               # Configuration
│   │   └── main.py             # Application entry
│   ├── tests/                  # Test suites
│   └── requirements.txt
│
├── 🔗 contracts/               # Solidity Smart Contracts
│   ├── contracts/              # Contract source code
│   ├── scripts/                # Deployment scripts
│   ├── test/                   # Contract tests
│   └── hardhat.config.js
│
├── 🧠 ml/                      # Machine Learning
│   ├── training/               # Training scripts
│   ├── models/                 # Model definitions
│   ├── services/               # ML services
│   └── data/                   # Training data
│
├── 🐳 Docker & Infrastructure
│   ├── docker-compose.yml      # Development setup
│   ├── docker-compose.prod.yml # Production setup
│   ├── nginx/                  # Reverse proxy config
│   └── scripts/                # Setup & deployment
│
└── 📋 Documentation
    ├── README.md               # This file
    ├── DEPLOYMENT.md           # Deployment guide
    └── .env.example            # Environment template
```

## 🛠️ Technology Stack

### Frontend
- **React 18** with TypeScript for type safety
- **Vite** for fast development and building
- **Tailwind CSS** for responsive styling
- **React Query** for data fetching and caching
- **Recharts** for data visualization
- **Ethers.js** for Web3 integration

### Backend
- **FastAPI** for high-performance APIs
- **SQLAlchemy** for database ORM
- **PostgreSQL** for persistent data storage
- **Redis** for caching and session management
- **Pydantic** for data validation
- **JWT** for authentication

### AI/ML Stack
- **PyTorch** for deep learning models
- **TensorFlow** for production ML
- **Scikit-learn** for traditional ML
- **MLflow** for experiment tracking
- **Pandas & NumPy** for data processing

### Blockchain
- **Solidity** for smart contracts
- **Hardhat** for development framework
- **OpenZeppelin** for secure contract libraries
- **Polygon** for low-cost transactions
- **Ethers.js** for blockchain interaction

### DevOps
- **Docker** for containerization
- **GitHub Actions** for CI/CD
- **Nginx** for reverse proxy
- **PostgreSQL** for data persistence
- **Redis** for caching

## 🔧 Development

### Backend Development
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Development
```bash
cd frontend
npm run dev
```

### Smart Contract Development
```bash
cd contracts
npx hardhat compile
npx hardhat test
npx hardhat node  # Local blockchain
```

### ML Model Training
```bash
cd ml/training
python train_lstm.py
python train_transformer.py
```

## 🧪 Testing

### Run All Tests
```bash
# Backend tests
cd backend && python -m pytest tests/ -v

# Frontend tests
cd frontend && npm test

# Contract tests
cd contracts && npx hardhat test

# Integration tests
docker-compose -f docker-compose.test.yml up --abort-on-container-exit
```

## 🚀 Deployment

### Development
```bash
docker-compose up -d
```

### Production
```bash
# Using deployment script
./scripts/deploy.sh production

# Or manually
docker-compose -f docker-compose.prod.yml up -d
```

### Smart Contracts
```bash
# Testnet (Mumbai)
cd contracts
npx hardhat run scripts/deploy.js --network polygon_mumbai

# Mainnet (Polygon)
npx hardhat run scripts/deploy.js --network polygon
```

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed deployment instructions.

## 📊 Key Features Walkthrough

### 1. Market Data Dashboard
- Real-time price charts with multiple timeframes
- Technical indicators (RSI, MACD, Bollinger Bands)
- Volume analysis and market depth
- Multi-exchange data aggregation

### 2. AI Predictions
- **LSTM Models**: Time series forecasting with 60-step sequences
- **Transformer Models**: Advanced pattern recognition with attention mechanisms
- **Reinforcement Learning**: Automated trading agents with DQN
- **Ensemble Methods**: Combining multiple models for better accuracy

### 3. Strategy Backtesting
- Historical performance simulation
- Risk-adjusted returns (Sharpe ratio, Sortino ratio)
- Drawdown analysis and risk metrics
- Parameter optimization with grid search

### 4. Portfolio Management
- Modern Portfolio Theory optimization
- Risk parity and factor-based allocation
- Rebalancing automation
- Performance attribution analysis

### 5. Web3 Integration
- Strategy performance staking
- Decentralized governance voting
- On-chain result verification
- Multi-signature wallet support

## 🔐 Security

### API Security
- JWT authentication with refresh tokens
- Rate limiting (10 req/s for API, 30 req/s general)
- CORS configuration
- Input validation and sanitization

### Smart Contract Security
- OpenZeppelin security standards
- Reentrancy protection
- Access control mechanisms
- Emergency pause functionality
- Comprehensive test coverage

### Infrastructure Security
- HTTPS/TLS encryption
- Security headers (HSTS, CSP, X-Frame-Options)
- Database connection encryption
- Regular security updates

## 📈 Performance

### Benchmarks
- **API Response Time**: < 100ms (95th percentile)
- **ML Inference**: < 50ms per prediction
- **Database Queries**: < 10ms average
- **Frontend Load Time**: < 2s initial load

### Scalability
- Horizontal scaling with load balancers
- Database read replicas
- Redis clustering
- CDN for static assets

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

### Development Workflow
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Code Standards
- **Python**: Black formatting, type hints, docstrings
- **TypeScript**: ESLint + Prettier, strict mode
- **Solidity**: Solhint, NatSpec documentation
- **Tests**: Minimum 80% coverage required

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- 📖 **Documentation**: Check our comprehensive guides
- 🐛 **Bug Reports**: Create an issue with detailed reproduction steps
- 💡 **Feature Requests**: Open a discussion with your ideas
- 💬 **Community**: Join our Discord/Telegram for real-time help

## 🙏 Acknowledgments

- **OpenZeppelin** for secure smart contract libraries
- **Binance API** for market data
- **CoinGecko API** for historical data
- **MLflow** for experiment tracking
- **FastAPI** for the excellent Python framework

## 📊 Project Status

- ✅ **Core Infrastructure**: Complete
- ✅ **Market Data Integration**: Complete
- ✅ **AI/ML Models**: Complete (LSTM, Transformer, RL)
- ✅ **Smart Contracts**: Complete with tests
- ✅ **Frontend UI**: Complete with responsive design
- ✅ **Backend APIs**: Complete with documentation
- ✅ **DevOps Pipeline**: Complete with CI/CD
- 🔄 **Advanced Features**: In development
- 🔄 **Mobile App**: Planned
- 🔄 **Additional Chains**: Planned (Ethereum, BSC, Avalanche)

---

**Built with ❤️ by the DeFiQuantAI Team**

*Empowering traders with AI-driven insights and decentralized finance innovation.*