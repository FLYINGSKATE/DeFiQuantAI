import torch
import torch.nn as nn
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error
import mlflow
import mlflow.pytorch

class CryptoLSTMModel(nn.Module):
    def __init__(self, input_size=5, hidden_size=50, num_layers=2, output_size=1, dropout=0.2):
        super(CryptoLSTMModel, self).__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers, 
                           batch_first=True, dropout=dropout)
        self.dropout = nn.Dropout(dropout)
        self.fc = nn.Linear(hidden_size, output_size)
        
    def forward(self, x):
        # Initialize hidden state
        h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        c0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        
        # Forward propagate LSTM
        out, _ = self.lstm(x, (h0, c0))
        
        # Apply dropout and get the last output
        out = self.dropout(out[:, -1, :])
        out = self.fc(out)
        
        return out

class CryptoPricePredictor:
    def __init__(self, sequence_length=60, features=['open', 'high', 'low', 'close', 'volume']):
        self.sequence_length = sequence_length
        self.features = features
        self.scaler = MinMaxScaler()
        self.model = None
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
    def prepare_data(self, df):
        """Prepare data for LSTM training"""
        # Scale the features
        scaled_data = self.scaler.fit_transform(df[self.features])
        
        X, y = [], []
        for i in range(self.sequence_length, len(scaled_data)):
            X.append(scaled_data[i-self.sequence_length:i])
            y.append(scaled_data[i, 3])  # Close price index
            
        return np.array(X), np.array(y)
    
    def train(self, df, epochs=100, batch_size=32, learning_rate=0.001):
        """Train the LSTM model"""
        mlflow.start_run()
        
        # Prepare data
        X, y = self.prepare_data(df)
        
        # Split data
        train_size = int(len(X) * 0.8)
        X_train, X_test = X[:train_size], X[train_size:]
        y_train, y_test = y[:train_size], y[train_size:]
        
        # Convert to tensors
        X_train = torch.FloatTensor(X_train).to(self.device)
        y_train = torch.FloatTensor(y_train).to(self.device)
        X_test = torch.FloatTensor(X_test).to(self.device)
        y_test = torch.FloatTensor(y_test).to(self.device)
        
        # Initialize model
        self.model = CryptoLSTMModel(
            input_size=len(self.features),
            hidden_size=50,
            num_layers=2,
            output_size=1
        ).to(self.device)
        
        criterion = nn.MSELoss()
        optimizer = torch.optim.Adam(self.model.parameters(), lr=learning_rate)
        
        # Training loop
        for epoch in range(epochs):
            self.model.train()
            
            # Forward pass
            outputs = self.model(X_train)
            loss = criterion(outputs.squeeze(), y_train)
            
            # Backward pass
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
            if epoch % 10 == 0:
                self.model.eval()
                with torch.no_grad():
                    test_outputs = self.model(X_test)
                    test_loss = criterion(test_outputs.squeeze(), y_test)
                    
                print(f'Epoch [{epoch}/{epochs}], Train Loss: {loss.item():.4f}, Test Loss: {test_loss.item():.4f}')
                
                # Log metrics to MLflow
                mlflow.log_metric("train_loss", loss.item(), step=epoch)
                mlflow.log_metric("test_loss", test_loss.item(), step=epoch)
        
        # Final evaluation
        self.model.eval()
        with torch.no_grad():
            train_pred = self.model(X_train).cpu().numpy()
            test_pred = self.model(X_test).cpu().numpy()
            
            train_mse = mean_squared_error(y_train.cpu().numpy(), train_pred.squeeze())
            test_mse = mean_squared_error(y_test.cpu().numpy(), test_pred.squeeze())
            
            mlflow.log_metric("final_train_mse", train_mse)
            mlflow.log_metric("final_test_mse", test_mse)
            
            # Log model
            mlflow.pytorch.log_model(self.model, "lstm_model")
            
        mlflow.end_run()
        
        return self.model
    
    def predict(self, data):
        """Make predictions using the trained model"""
        if self.model is None:
            raise ValueError("Model not trained yet")
            
        self.model.eval()
        with torch.no_grad():
            # Prepare input data
            scaled_data = self.scaler.transform(data[self.features])
            X = scaled_data[-self.sequence_length:].reshape(1, self.sequence_length, -1)
            X = torch.FloatTensor(X).to(self.device)
            
            # Make prediction
            prediction = self.model(X)
            
            # Inverse transform to get actual price
            dummy_array = np.zeros((1, len(self.features)))
            dummy_array[0, 3] = prediction.cpu().numpy()[0, 0]  # Close price index
            actual_prediction = self.scaler.inverse_transform(dummy_array)[0, 3]
            
            return actual_prediction

if __name__ == "__main__":
    # Example usage
    # This would typically load real market data
    np.random.seed(42)
    dates = pd.date_range('2023-01-01', periods=1000, freq='H')
    df = pd.DataFrame({
        'timestamp': dates,
        'open': np.random.randn(1000).cumsum() + 100,
        'high': np.random.randn(1000).cumsum() + 102,
        'low': np.random.randn(1000).cumsum() + 98,
        'close': np.random.randn(1000).cumsum() + 100,
        'volume': np.random.randint(1000, 10000, 1000)
    })
    
    predictor = CryptoPricePredictor()
    model = predictor.train(df, epochs=50)
    
    # Make a prediction
    prediction = predictor.predict(df.tail(100))
    print(f"Next price prediction: ${prediction:.2f}")