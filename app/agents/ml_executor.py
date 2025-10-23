"""
Machine Learning Pipeline Executor
Handles model training, evaluation, and iteration
"""
import pandas as pd
import numpy as np
import json
import os
import joblib
from datetime import datetime
from typing import Dict, Any, List, Tuple
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.metrics import (
    mean_squared_error, mean_absolute_error, r2_score,
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score
)
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import (
    RandomForestRegressor, RandomForestClassifier,
    GradientBoostingRegressor, GradientBoostingClassifier
)
from sklearn.linear_model import LinearRegression, LogisticRegression, Ridge, Lasso
from xgboost import XGBRegressor, XGBClassifier
from lightgbm import LGBMRegressor, LGBMClassifier
from catboost import CatBoostRegressor, CatBoostClassifier


class MLPipelineExecutor:
    """Execute ML pipeline with automatic model selection and iteration"""
    
    def __init__(self, model_folder: str):
        self.model_folder = model_folder
        self.models_registry = {}
        self.best_model = None
        self.best_score = float('-inf')
        
        # Model catalog
        self.regression_models = {
            'linear_regression': LinearRegression(),
            'ridge': Ridge(),
            'lasso': Lasso(),
            'random_forest': RandomForestRegressor(n_estimators=100, random_state=42),
            'gradient_boosting': GradientBoostingRegressor(n_estimators=100, random_state=42),
            'xgboost': XGBRegressor(n_estimators=100, random_state=42),
            'lightgbm': LGBMRegressor(n_estimators=100, random_state=42, verbose=-1),
            'catboost': CatBoostRegressor(n_estimators=100, random_state=42, verbose=False)
        }
        
        self.classification_models = {
            'logistic_regression': LogisticRegression(max_iter=1000, random_state=42),
            'random_forest': RandomForestClassifier(n_estimators=100, random_state=42),
            'gradient_boosting': GradientBoostingClassifier(n_estimators=100, random_state=42),
            'xgboost': XGBClassifier(n_estimators=100, random_state=42),
            'lightgbm': LGBMClassifier(n_estimators=100, random_state=42, verbose=-1),
            'catboost': CatBoostClassifier(n_estimators=100, random_state=42, verbose=False)
        }
    
    def detect_problem_type(self, target: pd.Series) -> str:
        """Automatically detect if it's regression or classification"""
        if pd.api.types.is_numeric_dtype(target):
            unique_ratio = target.nunique() / len(target)
            if unique_ratio < 0.05:  # Less than 5% unique values
                return 'classification'
            return 'regression'
        return 'classification'
    
    def prepare_data(self, df: pd.DataFrame, target_column: str) -> Tuple[pd.DataFrame, pd.Series]:
        """Prepare data for ML training"""
        # Separate features and target
        X = df.drop(columns=[target_column])
        y = df[target_column]
        
        # Handle missing values
        X = X.fillna(X.mean(numeric_only=True))
        X = X.fillna(X.mode().iloc[0])
        
        # Encode categorical variables
        for col in X.select_dtypes(include=['object', 'category']).columns:
            le = LabelEncoder()
            X[col] = le.fit_transform(X[col].astype(str))
        
        # Handle target encoding for classification
        if not pd.api.types.is_numeric_dtype(y):
            le = LabelEncoder()
            y = pd.Series(le.fit_transform(y), name=target_column)
        
        return X, y
    
    def train_single_model(self, 
                          model, 
                          X_train, 
                          X_test, 
                          y_train, 
                          y_test,
                          problem_type: str) -> Dict[str, Any]:
        """Train a single model and evaluate it"""
        # Train model
        model.fit(X_train, y_train)
        
        # Make predictions
        y_pred_train = model.predict(X_train)
        y_pred_test = model.predict(X_test)
        
        # Calculate metrics based on problem type
        if problem_type == 'regression':
            metrics = {
                'train_rmse': np.sqrt(mean_squared_error(y_train, y_pred_train)),
                'test_rmse': np.sqrt(mean_squared_error(y_test, y_pred_test)),
                'train_mae': mean_absolute_error(y_train, y_pred_train),
                'test_mae': mean_absolute_error(y_test, y_pred_test),
                'train_r2': r2_score(y_train, y_pred_train),
                'test_r2': r2_score(y_test, y_pred_test)
            }
            score = metrics['test_r2']
        else:
            metrics = {
                'train_accuracy': accuracy_score(y_train, y_pred_train),
                'test_accuracy': accuracy_score(y_test, y_pred_test),
                'train_precision': precision_score(y_train, y_pred_train, average='weighted', zero_division=0),
                'test_precision': precision_score(y_test, y_pred_test, average='weighted', zero_division=0),
                'train_recall': recall_score(y_train, y_pred_train, average='weighted', zero_division=0),
                'test_recall': recall_score(y_test, y_pred_test, average='weighted', zero_division=0),
                'train_f1': f1_score(y_train, y_pred_train, average='weighted', zero_division=0),
                'test_f1': f1_score(y_test, y_pred_test, average='weighted', zero_division=0)
            }
            score = metrics['test_f1']
        
        return {
            'model': model,
            'metrics': metrics,
            'score': score,
            'predictions': y_pred_test.tolist()
        }
    
    def train_all_models(self, 
                        X: pd.DataFrame, 
                        y: pd.Series,
                        problem_type: str,
                        test_size: float = 0.2) -> Dict[str, Any]:
        """Train multiple models and compare performance"""
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42
        )
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = pd.DataFrame(
            scaler.fit_transform(X_train),
            columns=X_train.columns,
            index=X_train.index
        )
        X_test_scaled = pd.DataFrame(
            scaler.transform(X_test),
            columns=X_test.columns,
            index=X_test.index
        )
        
        # Select models based on problem type
        models = self.regression_models if problem_type == 'regression' else self.classification_models
        
        results = {}
        for model_name, model in models.items():
            try:
                print(f"Training {model_name}...")
                result = self.train_single_model(
                    model, X_train_scaled, X_test_scaled, 
                    y_train, y_test, problem_type
                )
                results[model_name] = result
                
                # Track best model
                if result['score'] > self.best_score:
                    self.best_score = result['score']
                    self.best_model = {
                        'name': model_name,
                        'model': result['model'],
                        'scaler': scaler,
                        'metrics': result['metrics'],
                        'score': result['score']
                    }
            except Exception as e:
                print(f"Error training {model_name}: {str(e)}")
                results[model_name] = {'error': str(e)}
        
        return {
            'results': results,
            'best_model': self.best_model['name'] if self.best_model else None,
            'best_score': self.best_score,
            'problem_type': problem_type
        }
    
    def save_model(self, file_id: str, model_name: str = None) -> str:
        """Save the best model to disk"""
        if not self.best_model:
            raise ValueError("No model has been trained yet")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        model_name = model_name or self.best_model['name']
        filename = f"{file_id}_{model_name}_{timestamp}.joblib"
        model_path = os.path.join(self.model_folder, filename)
        
        # Save model and scaler together
        joblib.dump({
            'model': self.best_model['model'],
            'scaler': self.best_model['scaler'],
            'metrics': self.best_model['metrics'],
            'timestamp': timestamp,
            'file_id': file_id
        }, model_path)
        
        # Save metadata
        metadata_path = os.path.join(self.model_folder, f"{file_id}_{model_name}_{timestamp}_metadata.json")
        with open(metadata_path, 'w') as f:
            json.dump({
                'model_name': model_name,
                'metrics': self.best_model['metrics'],
                'score': self.best_model['score'],
                'timestamp': timestamp,
                'file_id': file_id
            }, f, indent=2)
        
        return model_path
    
    def improve_model(self, 
                     X: pd.DataFrame, 
                     y: pd.Series,
                     problem_type: str,
                     improvement_strategy: Dict[str, Any]) -> Dict[str, Any]:
        """
        Improve model based on AI suggestions
        """
        # This would implement the improvement strategy from AI orchestrator
        # For now, we'll do hyperparameter tuning on the best model
        
        if not self.best_model:
            return {'error': 'No model to improve'}
        
        model_name = self.best_model['name']
        base_model = self.regression_models[model_name] if problem_type == 'regression' else self.classification_models[model_name]
        
        # Define hyperparameter grids
        param_grids = {
            'random_forest': {
                'n_estimators': [100, 200, 300],
                'max_depth': [10, 20, 30, None],
                'min_samples_split': [2, 5, 10]
            },
            'xgboost': {
                'n_estimators': [100, 200, 300],
                'max_depth': [3, 5, 7],
                'learning_rate': [0.01, 0.1, 0.3]
            },
            'lightgbm': {
                'n_estimators': [100, 200, 300],
                'max_depth': [3, 5, 7],
                'learning_rate': [0.01, 0.1, 0.3]
            }
        }
        
        param_grid = param_grids.get(model_name, {})
        
        if not param_grid:
            return {'message': f'No hyperparameter tuning defined for {model_name}'}
        
        # Perform grid search
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        grid_search = GridSearchCV(
            base_model, param_grid, cv=5, 
            scoring='r2' if problem_type == 'regression' else 'f1_weighted',
            n_jobs=-1
        )
        
        grid_search.fit(X_train_scaled, y_train)
        
        # Evaluate improved model
        improved_result = self.train_single_model(
            grid_search.best_estimator_,
            X_train_scaled, X_test_scaled,
            y_train, y_test,
            problem_type
        )
        
        return {
            'best_params': grid_search.best_params_,
            'improved_score': improved_result['score'],
            'previous_score': self.best_score,
            'improvement': improved_result['score'] - self.best_score,
            'metrics': improved_result['metrics']
        }
