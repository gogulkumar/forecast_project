"""
Main Agent Controller
Orchestrates all agents and manages the workflow
"""
import os
import json
import pandas as pd
from typing import Dict, Any
from .data_processor import DataProcessingAgent
from .ai_orchestrator import AIAgentOrchestrator
from .ml_executor import MLPipelineExecutor


class AgentController:
    """Main controller that orchestrates all AI agents"""
    
    def __init__(self, upload_folder: str, processed_folder: str, model_folder: str):
        self.data_processor = DataProcessingAgent(upload_folder, processed_folder)
        self.ai_orchestrator = AIAgentOrchestrator()
        self.ml_executor = MLPipelineExecutor(model_folder)
        
        self.workflow_state = {}
        self.current_file_id = None
    
    def process_uploaded_file(self, file_id: str, stored_filename: str) -> Dict[str, Any]:
        """
        Step 1: Process uploaded file - clean data and generate metadata
        """
        try:
            self.current_file_id = file_id
            
            # Process the file
            result = self.data_processor.process_file(file_id, stored_filename)
            
            # Store in workflow state
            self.workflow_state[file_id] = {
                'step': 'data_processed',
                'result': result,
                'timestamp': pd.Timestamp.now().isoformat()
            }
            
            return {
                'success': True,
                'message': 'Data processed successfully!',
                'cleaning_report': result['cleaning_report'],
                'shape': result['metadata']['shape'],
                'sample_data': result['sample_data'][:5]
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def analyze_data_with_ai(self, file_id: str) -> Dict[str, Any]:
        """
        Step 2: Use AI to analyze data and create strategy
        """
        try:
            if file_id not in self.workflow_state:
                return {'success': False, 'error': 'File not processed yet'}
            
            metadata = self.workflow_state[file_id]['result']['metadata']
            
            # Get AI analysis
            analysis = self.ai_orchestrator.analyze_data_requirements(metadata)
            
            # Update workflow state
            self.workflow_state[file_id]['ai_analysis'] = analysis
            self.workflow_state[file_id]['step'] = 'ai_analyzed'
            
            return {
                'success': True,
                'message': 'AI analysis completed!',
                'analysis': analysis
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def train_ml_models(self, file_id: str, target_column: str) -> Dict[str, Any]:
        """
        Step 3: Train ML models based on AI recommendations
        """
        try:
            if file_id not in self.workflow_state:
                return {'success': False, 'error': 'File not processed yet'}
            
            # Load processed data
            data_path = self.workflow_state[file_id]['result']['csv_path']
            df = pd.read_csv(data_path)
            
            # Check if target column exists
            if target_column not in df.columns:
                return {
                    'success': False,
                    'error': f'Target column "{target_column}" not found. Available columns: {list(df.columns)}'
                }
            
            # Prepare data
            X, y = self.ml_executor.prepare_data(df, target_column)
            
            # Detect problem type
            problem_type = self.ml_executor.detect_problem_type(y)
            
            # Train all models
            training_results = self.ml_executor.train_all_models(X, y, problem_type)
            
            # Update workflow state
            self.workflow_state[file_id]['ml_results'] = training_results
            self.workflow_state[file_id]['step'] = 'models_trained'
            self.workflow_state[file_id]['target_column'] = target_column
            self.workflow_state[file_id]['problem_type'] = problem_type
            
            return {
                'success': True,
                'message': f'Trained {len(training_results["results"])} models!',
                'problem_type': problem_type,
                'best_model': training_results['best_model'],
                'best_score': training_results['best_score'],
                'all_results': {
                    name: {
                        'metrics': result.get('metrics', {}),
                        'score': result.get('score', 0)
                    } for name, result in training_results['results'].items()
                }
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def evaluate_and_improve(self, file_id: str) -> Dict[str, Any]:
        """
        Step 4: Evaluate model performance and improve if needed
        """
        try:
            if file_id not in self.workflow_state or 'ml_results' not in self.workflow_state[file_id]:
                return {'success': False, 'error': 'No models trained yet'}
            
            ml_results = self.workflow_state[file_id]['ml_results']
            best_model_name = ml_results['best_model']
            best_metrics = ml_results['results'][best_model_name]['metrics']
            
            # Define target metrics (these should ideally come from AI analysis)
            problem_type = self.workflow_state[file_id]['problem_type']
            if problem_type == 'regression':
                target_metrics = {'test_r2': 0.8, 'test_rmse': 0.2}
            else:
                target_metrics = {'test_f1': 0.85, 'test_accuracy': 0.85}
            
            # Get AI evaluation
            evaluation = self.ai_orchestrator.evaluate_model_performance(
                best_metrics, target_metrics
            )
            
            # Check if improvement is needed
            should_improve = evaluation.get('should_retry', False)
            
            if should_improve:
                # Load data and improve model
                data_path = self.workflow_state[file_id]['result']['csv_path']
                df = pd.read_csv(data_path)
                target_column = self.workflow_state[file_id]['target_column']
                
                X, y = self.ml_executor.prepare_data(df, target_column)
                
                improvement_result = self.ml_executor.improve_model(
                    X, y, problem_type, evaluation
                )
                
                self.workflow_state[file_id]['improvement_result'] = improvement_result
            
            return {
                'success': True,
                'evaluation': evaluation,
                'improved': should_improve,
                'improvement_result': self.workflow_state[file_id].get('improvement_result')
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def save_final_model(self, file_id: str) -> Dict[str, Any]:
        """
        Step 5: Save the final model for download
        """
        try:
            if file_id not in self.workflow_state:
                return {'success': False, 'error': 'File not processed yet'}
            
            model_path = self.ml_executor.save_model(file_id)
            
            self.workflow_state[file_id]['model_path'] = model_path
            self.workflow_state[file_id]['step'] = 'completed'
            
            return {
                'success': True,
                'message': 'Model saved successfully!',
                'model_path': model_path,
                'download_filename': os.path.basename(model_path)
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def chat(self, message: str, file_id: str = None) -> str:
        """
        Handle chat messages with context
        """
        context = None
        if file_id and file_id in self.workflow_state:
            context = {
                'step': self.workflow_state[file_id].get('step'),
                'metadata': self.workflow_state[file_id].get('result', {}).get('metadata', {}),
                'ml_results': self.workflow_state[file_id].get('ml_results', {})
            }
        
        return self.ai_orchestrator.chat_with_user(message, context)
    
    def get_workflow_status(self, file_id: str) -> Dict[str, Any]:
        """Get current workflow status for a file"""
        if file_id not in self.workflow_state:
            return {'status': 'not_started'}
        
        return {
            'status': self.workflow_state[file_id].get('step', 'unknown'),
            'timestamp': self.workflow_state[file_id].get('timestamp')
        }
    
    def run_complete_pipeline(self, file_id: str, stored_filename: str, target_column: str) -> Dict[str, Any]:
        """
        Run the complete pipeline automatically
        """
        results = {
            'steps': []
        }
        
        # Step 1: Process data
        step1 = self.process_uploaded_file(file_id, stored_filename)
        results['steps'].append({'step': 'data_processing', 'result': step1})
        if not step1['success']:
            return results
        
        # Step 2: AI Analysis
        step2 = self.analyze_data_with_ai(file_id)
        results['steps'].append({'step': 'ai_analysis', 'result': step2})
        if not step2['success']:
            return results
        
        # Step 3: Train models
        step3 = self.train_ml_models(file_id, target_column)
        results['steps'].append({'step': 'ml_training', 'result': step3})
        if not step3['success']:
            return results
        
        # Step 4: Evaluate and improve
        step4 = self.evaluate_and_improve(file_id)
        results['steps'].append({'step': 'evaluation', 'result': step4})
        
        # Step 5: Save model
        step5 = self.save_final_model(file_id)
        results['steps'].append({'step': 'model_save', 'result': step5})
        
        return results
