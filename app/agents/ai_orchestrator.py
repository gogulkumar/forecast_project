"""
AI Agent Orchestrator
Uses GPT-4 to intelligently analyze data and determine optimal ML strategies
"""
import os
import json
from typing import Dict, Any, List
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class AIAgentOrchestrator:
    """AI Agent that uses GPT-4 to make intelligent decisions about data processing and ML"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.model = "gpt-4-turbo-preview"
        self.conversation_history = []
    
    def analyze_data_requirements(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Use GPT-4 to analyze data and determine preprocessing requirements
        """
        prompt = f"""
You are an expert data scientist. Analyze this dataset metadata and provide comprehensive recommendations.

DATASET METADATA:
{json.dumps(metadata, indent=2)}

Provide a detailed analysis including:

1. DATA QUALITY ASSESSMENT:
   - Overall data quality score (0-100)
   - Key data quality issues identified
   - Recommended data cleaning steps

2. EXPLORATORY DATA ANALYSIS PLAN:
   - Statistical analyses to perform
   - Visualizations to create
   - Key patterns to look for

3. FEATURE ENGINEERING STRATEGY:
   - Features to create
   - Features to transform (log, polynomial, etc.)
   - Feature selection methods to apply
   - Reasoning for each recommendation

4. DATA PREPROCESSING PIPELINE:
   - Missing value handling strategy
   - Outlier detection and treatment
   - Encoding strategy for categorical variables
   - Scaling/normalization requirements
   - Feature extraction methods

5. MACHINE LEARNING RECOMMENDATIONS:
   - Problem type (regression, classification, time series, etc.)
   - Suggested algorithms (rank by expected performance)
   - Why each algorithm is suitable
   - Cross-validation strategy
   - Hyperparameter tuning approach

6. EVALUATION METRICS:
   - Primary metric to optimize
   - Secondary metrics to monitor
   - Minimum acceptable performance threshold

Respond in valid JSON format with these exact keys: data_quality, eda_plan, feature_engineering, preprocessing, ml_strategy, evaluation_metrics
"""
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are an expert data scientist and ML engineer. Always respond with valid, well-structured JSON."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.7
        )
        
        analysis = json.loads(response.choices[0].message.content)
        self.conversation_history.append({
            'role': 'analysis',
            'content': analysis
        })
        
        return analysis
    
    def generate_feature_engineering_code(self, 
                                         metadata: Dict[str, Any], 
                                         strategy: Dict[str, Any]) -> str:
        """
        Generate Python code for feature engineering based on strategy
        """
        prompt = f"""
Given this dataset metadata and feature engineering strategy, generate complete Python code for feature engineering.

METADATA:
{json.dumps(metadata, indent=2)}

STRATEGY:
{json.dumps(strategy, indent=2)}

Generate production-ready Python code that:
1. Loads the data from JSON
2. Performs all recommended feature engineering
3. Handles edge cases and errors
4. Returns the transformed dataframe

The code should be a complete function that takes a dataframe as input and returns a transformed dataframe.
Use pandas, numpy, and sklearn where appropriate.
"""
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are an expert Python developer. Generate clean, efficient, production-ready code."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        
        return response.choices[0].message.content
    
    def select_ml_models(self, 
                        problem_type: str, 
                        data_characteristics: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Select and rank ML models based on problem type and data characteristics
        """
        prompt = f"""
Select the best machine learning models for this problem.

PROBLEM TYPE: {problem_type}

DATA CHARACTERISTICS:
{json.dumps(data_characteristics, indent=2)}

Recommend 5 ML models ranked by expected performance. For each model provide:
- Model name
- Expected performance (High/Medium/Low)
- Why it's suitable for this data
- Key hyperparameters to tune
- Estimated training time
- Pros and cons

Respond in valid JSON format as an array of model objects.
"""
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are an ML expert. Provide practical, data-driven model recommendations in JSON format."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.7
        )
        
        result = json.loads(response.choices[0].message.content)
        return result.get('models', [])
    
    def evaluate_model_performance(self, 
                                   metrics: Dict[str, float], 
                                   target_metrics: Dict[str, float]) -> Dict[str, Any]:
        """
        Evaluate if model performance is acceptable and suggest improvements
        """
        prompt = f"""
Evaluate this model's performance and provide recommendations.

ACHIEVED METRICS:
{json.dumps(metrics, indent=2)}

TARGET METRICS:
{json.dumps(target_metrics, indent=2)}

Provide:
1. Performance assessment (meets/below expectations)
2. Specific issues identified
3. Concrete improvement strategies:
   - Hyperparameter adjustments
   - Feature engineering changes
   - Different algorithms to try
   - Data augmentation ideas
4. Whether to retry training
5. Expected improvement from each suggestion

Respond in valid JSON format.
"""
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are an ML expert focused on model improvement. Provide actionable recommendations in JSON."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.7
        )
        
        return json.loads(response.choices[0].message.content)
    
    def chat_with_user(self, user_message: str, context: Dict[str, Any] = None) -> str:
        """
        Interactive chat with user about data analysis and ML
        """
        messages = [
            {"role": "system", "content": """You are an AI forecasting expert assistant. 
            You help users understand their data, make informed decisions about ML models, 
            and interpret results. Be conversational, helpful, and educational."""}
        ]
        
        # Add context if provided
        if context:
            messages.append({
                "role": "system", 
                "content": f"Current context: {json.dumps(context)}"
            })
        
        # Add conversation history (last 10 messages)
        messages.extend(self.conversation_history[-10:])
        
        # Add user message
        messages.append({"role": "user", "content": user_message})
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.8,
            max_tokens=1000
        )
        
        assistant_message = response.choices[0].message.content
        
        # Update conversation history
        self.conversation_history.append({"role": "user", "content": user_message})
        self.conversation_history.append({"role": "assistant", "content": assistant_message})
        
        return assistant_message
    
    def explain_predictions(self, 
                           predictions: List[float], 
                           features: List[str],
                           model_type: str) -> str:
        """
        Generate human-readable explanation of predictions
        """
        prompt = f"""
Explain these model predictions in simple terms.

MODEL TYPE: {model_type}
FEATURES USED: {', '.join(features)}
SAMPLE PREDICTIONS: {predictions[:10]}

Provide:
1. What the predictions mean
2. Key drivers of the predictions
3. Confidence in the predictions
4. Practical interpretation for business use

Write in clear, non-technical language.
"""
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You explain ML predictions in simple, business-friendly language."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        
        return response.choices[0].message.content
