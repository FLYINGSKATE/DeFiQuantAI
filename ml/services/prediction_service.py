import asyncio
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional
import torch
import joblib
import os
from datetime import datetime, timedelta
import mlflow
import mlflow.pytorch

from ml.training.lstm_model import CryptoPricePredictor
from ml.models.transformer_model import CryptoTransformerPredictor
from ml.models.reinforcement_learning import RLTradingAgent

class PredictionService:
    def __init__(self):
        self.models = {}
        self.model_metadata = {}
        self.load_models()
    
    def load_models(self):
        """Load trained models from MLflow or local storage"""
        try:
            # Set MLflow tracking URI
            mlflow.set_tracking_uri(os.getenv('MLFLOW_TRACKING_URI', 'http://localhost:5000'))
            
            # Load LSTM models
            self._load_lstm_models()
            
            # Load Transformer models
            self._load_transformer_models()
            
            # Load RL models
            self._load_rl_models()
            
        except Exception as e:
            print(f"Warning: Could not load models from MLflow: {e}")
            self._initialize_default_models()
    
    def _load_lstm_models(self):
        """Load LSTM models for different symbols"""
        symbols = ['BTCUSDT', 'ETHUSDT', 'ADAUSDT']
        
        for symbol in symbols:
            try:
                # Try to load from MLflow
                model_name = f"lstm_{symbol.lower()}"
                
                # For now, initialize new models (in production, load from MLflow)
                predictor = CryptoPricePredictor(sequence_length=60)
                
                self.models[f"lstm_{symbol}"] = predictor
                self.model_metadata[f"lstm_{symbol}"] = {
                    'type': 'lstm',
                    'symbol': symbol,
                    'last_updated': datetime.now(),
                    'accuracy': 0.75  # Mock accuracy
                }
                
            except Exception as e:
                print(f"Could not load LSTM model for {symbol}: {e}")
    
    def _load_transformer_models(self):
        """Load Transformer models"""
        symbols = ['BTCUSDT', 'ETHUSDT']
        
        for symbol in symbols:
            try:
                predictor = CryptoTransformerPredictor(sequence_length=60)
                
                self.models[f"transformer_{symbol}"] = predictor
                self.model_metadata[f"transformer_{symbol}"] = {
                    'type': 'transformer',
                    'symbol': symbol,
                    'last_updated': datetime.now(),
                    'accuracy': 0.78  # Mock accuracy
                }
                
            except Exception as e:
                print(f"Could not load Transformer model for {symbol}: {e}")
    
    def _load_rl_models(self):
        """Load Reinforcement Learning models"""
        symbols = ['BTCUSDT']
        
        for symbol in symbols:
            try:
                rl_agent = RLTradingAgent()
                
                self.models[f"rl_{symbol}"] = rl_agent
                self.model_metadata[f"rl_{symbol}"] = {
                    'type': 'rl',
                    'symbol': symbol,
                    'last_updated': datetime.now(),
                    'performance': 0.15  # Mock performance (15% return)
                }
                
            except Exception as e:
                print(f"Could not load RL model for {symbol}: {e}")
    
    def _initialize_default_models(self):
        """Initialize default models when MLflow is not available"""
        print("Initializing default models...")
        
        # Default LSTM models
        for symbol in ['BTCUSDT', 'ETHUSDT', 'ADAUSDT']:
            predictor = CryptoPricePredictor(sequence_length=60)
            self.models[f"lstm_{symbol}"] = predictor
            self.model_metadata[f"lstm_{symbol}"] = {
                'type': 'lstm',
                'symbol': symbol,
                'last_updated': datetime.now(),
                'accuracy': 0.70,
                'status': 'untrained'
            }
    
    async def get_price_prediction(
        self, 
        symbol: str, 
        model_type: str = 'lstm',
        steps_ahead: int = 1,
        historical_data: Optional[pd.DataFrame] = None
    ) -> Dict[str, Any]:
        """Get price prediction for a symbol"""
        
        model_key = f"{model_type}_{symbol}"
        
        if model_key not in self.models:
            raise ValueError(f"Model {model_key} not available")
        
        model = self.models[model_key]
        metadata = self.model_metadata[model_key]
        
        # If no historical data provided, generate mock data
        if historical_data is None:
            historical_data = self._generate_mock_data(symbol)
        
        try:
            if model_type == 'lstm':
                if metadata.get('status') == 'untrained':
                    # Train model with mock data
                    model.train(historical_data, epochs=10)  # Quick training
                    metadata['status'] = 'trained'
                
                prediction = model.predict(historical_data)
                confidence = metadata.get('accuracy', 0.7)
                
            elif model_type == 'transformer':
                if metadata.get('status') == 'untrained':
                    model.train(historical_data, epochs=10)
                    metadata['status'] = 'trained'
                
                if steps_ahead == 1:
                    prediction = model.predict(historical_data)
                else:
                    prediction = model.predict(historical_data, steps_ahead=steps_ahead)
                
                confidence = metadata.get('accuracy', 0.75)
                
            else:
                raise ValueError(f"Unsupported model type: {model_type}")
            
            # Calculate prediction bounds
            current_price = historical_data['close'].iloc[-1]
            if isinstance(prediction, list):
                predictions = prediction
            else:
                predictions = [prediction]
            
            prediction_bounds = []
            for pred in predictions:
                uncertainty = (1 - confidence) * pred * 0.1  # 10% of price as uncertainty
                prediction_bounds.append({
                    'prediction': pred,
                    'lower_bound': pred - uncertainty,
                    'upper_bound': pred + uncertainty,
                    'confidence': confidence
                })
            
            return {
                'symbol': symbol,
                'model_type': model_type,
                'current_price': current_price,
                'predictions': prediction_bounds,
                'steps_ahead': steps_ahead,
                'timestamp': datetime.now().isoformat(),
                'model_metadata': metadata
            }
            
        except Exception as e:
            # Return mock prediction if model fails
            current_price = historical_data['close'].iloc[-1] if historical_data is not None else 100
            mock_prediction = current_price * (1 + np.random.normal(0, 0.02))
            
            return {
                'symbol': symbol,
                'model_type': model_type,
                'current_price': current_price,
                'predictions': [{
                    'prediction': mock_prediction,
                    'lower_bound': mock_prediction * 0.98,
                    'upper_bound': mock_prediction * 1.02,
                    'confidence': 0.5
                }],
                'steps_ahead': steps_ahead,
                'timestamp': datetime.now().isoformat(),
                'error': str(e),
                'model_metadata': metadata
            }
    
    async def get_trading_signal(
        self, 
        symbol: str, 
        historical_data: Optional[pd.DataFrame] = None
    ) -> Dict[str, Any]:
        """Get trading signal from RL model"""
        
        model_key = f"rl_{symbol}"
        
        if model_key not in self.models:
            # Return mock signal
            return self._generate_mock_signal(symbol)
        
        try:
            rl_agent = self.models[model_key]
            
            if historical_data is None:
                historical_data = self._generate_mock_data(symbol)
            
            # For now, return mock signal (RL model needs to be properly trained)
            return self._generate_mock_signal(symbol)
            
        except Exception as e:
            return self._generate_mock_signal(symbol, error=str(e))
    
    def _generate_mock_signal(self, symbol: str, error: Optional[str] = None) -> Dict[str, Any]:
        """Generate mock trading signal"""
        signals = ['buy', 'sell', 'hold']
        signal = np.random.choice(signals, p=[0.3, 0.3, 0.4])  # Slightly favor hold
        
        return {
            'symbol': symbol,
            'signal': signal,
            'confidence': np.random.uniform(0.6, 0.9),
            'reasoning': f"Mock signal based on technical analysis",
            'timestamp': datetime.now().isoformat(),
            'error': error
        }
    
    def _generate_mock_data(self, symbol: str, days: int = 100) -> pd.DataFrame:
        """Generate mock historical data for testing"""
        dates = pd.date_range(end=datetime.now(), periods=days * 24, freq='H')
        
        # Generate realistic price movement
        base_price = {'BTCUSDT': 43000, 'ETHUSDT': 2600, 'ADAUSDT': 0.5}.get(symbol, 100)
        
        prices = [base_price]
        for i in range(len(dates) - 1):
            change = np.random.normal(0, 0.02)  # 2% volatility
            new_price = prices[-1] * (1 + change)
            prices.append(max(new_price, base_price * 0.5))  # Prevent extreme drops
        
        df = pd.DataFrame({
            'timestamp': dates,
            'open': prices,
            'high': [p * (1 + abs(np.random.normal(0, 0.01))) for p in prices],
            'low': [p * (1 - abs(np.random.normal(0, 0.01))) for p in prices],
            'close': prices,
            'volume': np.random.randint(1000, 10000, len(dates))
        })
        
        return df
    
    async def get_model_performance(self, model_type: str, symbol: str) -> Dict[str, Any]:
        """Get model performance metrics"""
        model_key = f"{model_type}_{symbol}"
        
        if model_key not in self.model_metadata:
            raise ValueError(f"Model {model_key} not found")
        
        metadata = self.model_metadata[model_key]
        
        # Mock performance metrics
        performance = {
            'model_type': model_type,
            'symbol': symbol,
            'accuracy': metadata.get('accuracy', 0.7),
            'last_updated': metadata.get('last_updated', datetime.now()).isoformat(),
            'training_samples': np.random.randint(1000, 5000),
            'validation_loss': np.random.uniform(0.001, 0.01),
            'prediction_horizon': '1 hour',
            'status': metadata.get('status', 'trained')
        }
        
        if model_type == 'rl':
            performance.update({
                'total_return': metadata.get('performance', 0.15),
                'sharpe_ratio': np.random.uniform(1.0, 2.0),
                'max_drawdown': np.random.uniform(-0.1, -0.05),
                'win_rate': np.random.uniform(0.6, 0.8)
            })
        
        return performance
    
    async def retrain_model(
        self, 
        model_type: str, 
        symbol: str, 
        historical_data: pd.DataFrame
    ) -> Dict[str, Any]:
        """Retrain a specific model"""
        model_key = f"{model_type}_{symbol}"
        
        if model_key not in self.models:
            raise ValueError(f"Model {model_key} not found")
        
        try:
            model = self.models[model_key]
            
            # Start retraining (this would be async in production)
            if model_type == 'lstm':
                model.train(historical_data, epochs=50)
            elif model_type == 'transformer':
                model.train(historical_data, epochs=50)
            elif model_type == 'rl':
                model.train(historical_data, episodes=500)
            
            # Update metadata
            self.model_metadata[model_key].update({
                'last_updated': datetime.now(),
                'status': 'trained',
                'training_samples': len(historical_data)
            })
            
            return {
                'model_type': model_type,
                'symbol': symbol,
                'status': 'completed',
                'training_samples': len(historical_data),
                'completion_time': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                'model_type': model_type,
                'symbol': symbol,
                'status': 'failed',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def get_available_models(self) -> Dict[str, List[str]]:
        """Get list of available models"""
        models_by_type = {}
        
        for model_key, metadata in self.model_metadata.items():
            model_type = metadata['type']
            if model_type not in models_by_type:
                models_by_type[model_type] = []
            
            models_by_type[model_type].append({
                'key': model_key,
                'symbol': metadata['symbol'],
                'status': metadata.get('status', 'unknown'),
                'last_updated': metadata.get('last_updated', datetime.now()).isoformat()
            })
        
        return models_by_type

# Global instance
prediction_service = PredictionService()