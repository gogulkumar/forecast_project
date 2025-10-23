"""
Data Processing Agent
Handles data loading, cleaning, and preprocessing
"""
import pandas as pd
import numpy as np
import json
import os
from datetime import datetime
from typing import Dict, Any, Tuple


class DataProcessingAgent:
    """Agent for data processing and cleaning"""
    
    def __init__(self, upload_folder: str, processed_folder: str):
        self.upload_folder = upload_folder
        self.processed_folder = processed_folder
    
    def load_data(self, file_path: str) -> pd.DataFrame:
        """Load data from CSV or Excel file"""
        file_extension = file_path.rsplit('.', 1)[1].lower()
        
        if file_extension == 'csv':
            return pd.read_csv(file_path)
        elif file_extension in ['xlsx', 'xls']:
            return pd.read_excel(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_extension}")
    
    def clean_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Clean data by removing completely null rows and columns
        Returns cleaned dataframe and cleaning report
        """
        original_shape = df.shape
        cleaning_report = {
            'original_rows': original_shape[0],
            'original_columns': original_shape[1],
            'removed_rows': 0,
            'removed_columns': 0,
            'removed_column_names': [],
            'null_threshold': 1.0
        }
        
        # Remove columns that are completely null
        null_columns = df.columns[df.isnull().all()].tolist()
        df_cleaned = df.dropna(axis=1, how='all')
        cleaning_report['removed_columns'] = len(null_columns)
        cleaning_report['removed_column_names'] = null_columns
        
        # Remove rows that are completely null
        initial_rows = len(df_cleaned)
        df_cleaned = df_cleaned.dropna(axis=0, how='all')
        cleaning_report['removed_rows'] = initial_rows - len(df_cleaned)
        
        cleaning_report['final_rows'] = df_cleaned.shape[0]
        cleaning_report['final_columns'] = df_cleaned.shape[1]
        
        return df_cleaned, cleaning_report
    
    def generate_metadata(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Generate comprehensive metadata about the dataset"""
        metadata = {
            'timestamp': datetime.now().isoformat(),
            'shape': {
                'rows': df.shape[0],
                'columns': df.shape[1]
            },
            'memory_usage_mb': df.memory_usage(deep=True).sum() / (1024 * 1024),
            'columns': {},
            'data_types': df.dtypes.astype(str).to_dict(),
            'missing_values': df.isnull().sum().to_dict(),
            'missing_percentages': (df.isnull().sum() / len(df) * 100).to_dict(),
            'duplicate_rows': df.duplicated().sum(),
            'statistics': {}
        }
        
        # Analyze each column
        for col in df.columns:
            col_info = {
                'dtype': str(df[col].dtype),
                'non_null_count': df[col].count(),
                'null_count': df[col].isnull().sum(),
                'null_percentage': (df[col].isnull().sum() / len(df) * 100),
                'unique_count': df[col].nunique(),
                'is_unique': df[col].nunique() == len(df)
            }
            
            # Numeric columns
            if pd.api.types.is_numeric_dtype(df[col]):
                col_info.update({
                    'min': float(df[col].min()) if pd.notna(df[col].min()) else None,
                    'max': float(df[col].max()) if pd.notna(df[col].max()) else None,
                    'mean': float(df[col].mean()) if pd.notna(df[col].mean()) else None,
                    'median': float(df[col].median()) if pd.notna(df[col].median()) else None,
                    'std': float(df[col].std()) if pd.notna(df[col].std()) else None,
                    'q25': float(df[col].quantile(0.25)) if pd.notna(df[col].quantile(0.25)) else None,
                    'q75': float(df[col].quantile(0.75)) if pd.notna(df[col].quantile(0.75)) else None,
                    'skewness': float(df[col].skew()) if pd.notna(df[col].skew()) else None,
                    'kurtosis': float(df[col].kurtosis()) if pd.notna(df[col].kurtosis()) else None,
                    'zeros_count': int((df[col] == 0).sum()),
                    'negative_count': int((df[col] < 0).sum()) if df[col].dtype in ['int64', 'float64'] else 0
                })
            
            # Categorical/Object columns
            elif pd.api.types.is_object_dtype(df[col]) or pd.api.types.is_categorical_dtype(df[col]):
                value_counts = df[col].value_counts()
                col_info.update({
                    'most_common': value_counts.head(5).to_dict() if len(value_counts) > 0 else {},
                    'cardinality': len(value_counts),
                    'is_high_cardinality': len(value_counts) > len(df) * 0.5
                })
            
            # Datetime columns
            elif pd.api.types.is_datetime64_any_dtype(df[col]):
                col_info.update({
                    'min_date': df[col].min().isoformat() if pd.notna(df[col].min()) else None,
                    'max_date': df[col].max().isoformat() if pd.notna(df[col].max()) else None,
                    'date_range_days': (df[col].max() - df[col].min()).days if pd.notna(df[col].min()) else None
                })
            
            metadata['columns'][col] = col_info
        
        # Overall statistics
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if numeric_cols:
            metadata['statistics'] = {
                'numeric_columns': numeric_cols,
                'categorical_columns': df.select_dtypes(include=['object', 'category']).columns.tolist(),
                'datetime_columns': df.select_dtypes(include=['datetime64']).columns.tolist(),
                'correlation_matrix': df[numeric_cols].corr().to_dict() if len(numeric_cols) > 1 else {}
            }
        
        return metadata
    
    def save_processed_data(self, df: pd.DataFrame, file_id: str, format: str = 'json') -> str:
        """Save processed data to disk"""
        if format == 'json':
            output_path = os.path.join(self.processed_folder, f"{file_id}_data.json")
            df.to_json(output_path, orient='records', indent=2)
        elif format == 'csv':
            output_path = os.path.join(self.processed_folder, f"{file_id}_data.csv")
            df.to_csv(output_path, index=False)
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        return output_path
    
    def save_metadata(self, metadata: Dict[str, Any], file_id: str) -> str:
        """Save metadata to JSON file"""
        output_path = os.path.join(self.processed_folder, f"{file_id}_metadata.json")
        with open(output_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        return output_path
    
    def process_file(self, file_id: str, stored_filename: str) -> Dict[str, Any]:
        """
        Complete processing pipeline for a file
        Returns processing results
        """
        file_path = os.path.join(self.upload_folder, stored_filename)
        
        # Load data
        df = self.load_data(file_path)
        
        # Clean data
        df_cleaned, cleaning_report = self.clean_data(df)
        
        # Generate metadata
        metadata = self.generate_metadata(df_cleaned)
        
        # Save processed data
        data_path = self.save_processed_data(df_cleaned, file_id, format='json')
        csv_path = self.save_processed_data(df_cleaned, file_id, format='csv')
        metadata_path = self.save_metadata(metadata, file_id)
        
        return {
            'success': True,
            'file_id': file_id,
            'cleaning_report': cleaning_report,
            'metadata': metadata,
            'data_path': data_path,
            'csv_path': csv_path,
            'metadata_path': metadata_path,
            'sample_data': df_cleaned.head(10).to_dict('records')
        }
