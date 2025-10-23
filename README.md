# AI Forecasting Chatbot 🤖📊

An intelligent, agentic AI-powered forecasting system that automatically analyzes data, selects optimal ML models, and provides downloadable trained models. Built with Flask, OpenAI GPT-4, and modern machine learning frameworks.

## 🌟 Features

### 🎯 Core Capabilities
- **Intelligent File Upload**: Upload CSV/Excel files with persistent storage
- **Automated Data Cleaning**: Removes null rows/columns and validates data quality
- **AI-Powered Analysis**: GPT-4 analyzes your data and recommends optimal strategies
- **Smart Feature Engineering**: AI suggests and implements feature transformations
- **Auto ML Pipeline**: Tests multiple algorithms and selects the best performer
- **Iterative Improvement**: Automatically retries with better hyperparameters if accuracy is low
- **Model Download**: Download trained models in .joblib format
- **Interactive Chat**: Ask questions about your data and get expert insights

### 🧠 Agentic AI Framework
- **Data Processing Agent**: Cleans, validates, and prepares data
- **AI Orchestrator Agent**: Uses GPT-4 for intelligent decision-making
- **ML Executor Agent**: Trains and evaluates multiple models
- **Controller Agent**: Orchestrates the complete workflow

### 📈 Supported ML Algorithms
- Linear Regression, Ridge, Lasso
- Random Forest (Regression & Classification)
- Gradient Boosting
- XGBoost
- LightGBM
- CatBoost
- And more...

## 📁 Project Structure

```
forecast_project/
├── app/
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── controller.py          # Main orchestrator
│   │   ├── data_processor.py      # Data cleaning agent
│   │   ├── ai_orchestrator.py     # GPT-4 powered agent
│   │   └── ml_executor.py         # ML training agent
│   ├── templates/
│   │   └── index.html             # Beautiful UI
│   ├── __init__.py
│   └── main.py                    # Flask application
├── .github/
│   └── workflows/
│       └── deploy.yml             # CI/CD pipeline
├── uploads/                       # Uploaded files (created at runtime)
├── processed_data/                # Processed datasets (created at runtime)
├── models/                        # Trained models (created at runtime)
├── .env                          # Environment variables (API keys)
├── .env.example                  # Template for .env
├── Dockerfile                    # Docker configuration
├── .dockerignore
├── .gitignore
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## � Quick Start

### Prerequisites

- Python 3.11+
- Docker
- Git

### Run Locally (without Docker)

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python -m app.main
```

3. Access the API:
- Home: http://localhost:5000/
- Health: http://localhost:5000/health
- Forecast: http://localhost:5000/forecast

## 🐳 Docker

### Build the Docker Image

```bash
docker build -t forecast_project .
```

### Run the Docker Container

```bash
docker run -p 5000:5000 forecast_project
```

### Test the Container

```bash
curl http://localhost:5000/health
```

## 🔄 CI/CD Pipeline

The project uses GitHub Actions for automatic deployment:

### Workflow Triggers

- Push to `main` or `develop` branches
- Pull requests to `main` branch

### What Happens

1. **Build**: Docker image is built from the Dockerfile
2. **Push**: Image is pushed to GitHub Container Registry
3. **Tag**: Image is tagged with branch name, SHA, and `latest`
4. **Deploy**: Ready for deployment (deployment step commented out)

### Container Registry

Images are available at:
```
ghcr.io/gogulkumar/forecast_project:latest
```

## 📦 Pulling the Image

```bash
# Login to GitHub Container Registry
echo $GITHUB_TOKEN | docker login ghcr.io -u USERNAME --password-stdin

# Pull the image
docker pull ghcr.io/gogulkumar/forecast_project:latest

# Run the container
docker run -d -p 5000:5000 --name forecast_app ghcr.io/gogulkumar/forecast_project:latest
```

## 🚢 Deployment

### Automatic Deployment (Optional)

To enable automatic deployment to your server:

1. Add these secrets to your GitHub repository:
   - `SERVER_HOST`: Your server's IP or hostname
   - `SERVER_USER`: SSH username
   - `SERVER_SSH_KEY`: Private SSH key

2. Uncomment the deployment step in `.github/workflows/deploy.yml`

### Manual Deployment

On your server:

```bash
# Pull the latest image
docker pull ghcr.io/gogulkumar/forecast_project:latest

# Stop and remove old container
docker stop forecast_project || true
docker rm forecast_project || true

# Run new container
docker run -d \
  --name forecast_project \
  --restart unless-stopped \
  -p 5000:5000 \
  ghcr.io/gogulkumar/forecast_project:latest
```

## 📝 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Welcome message and version |
| `/health` | GET | Health check endpoint |
| `/forecast` | GET | Forecast endpoint (customize as needed) |

## 🔧 Configuration

### Environment Variables

- `PORT`: Application port (default: 5000)
- `PYTHONUNBUFFERED`: Python output buffering (default: 1)

### Modify the Application

Edit `app/main.py` to add your forecasting logic and additional endpoints.

## 📊 Monitoring

The Docker container includes a health check that runs every 30 seconds:

```bash
docker ps  # Check container status
docker logs forecast_project  # View logs
```

## 🤝 Contributing

1. Create a feature branch
2. Make your changes
3. Push to GitHub
4. GitHub Actions will automatically build and test
5. Create a Pull Request

## 📄 License

This project is open source and available under the MIT License.

## 🔗 Links

- Repository: https://github.com/gogulkumar/forecast_project
- Container Registry: https://github.com/gogulkumar/forecast_project/pkgs/container/forecast_project
- Issues: https://github.com/gogulkumar/forecast_project/issues

## 💡 Next Steps

- Add your forecasting model to `app/main.py`
- Configure database connections if needed
- Set up monitoring and logging
- Add unit tests
- Configure production deployment
