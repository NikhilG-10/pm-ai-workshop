# Excuse Email Draft Tool

A complete web application that generates professional excuse emails using Databricks Model Serving LLM. Built with FastAPI backend and React frontend, designed to work locally and deploy seamlessly to Databricks Apps.

## 🚀 Features

- **Modern UI**: Clean, responsive design with Tailwind CSS
- **Smart Email Generation**: Context-aware excuse emails based on category, tone, and seriousness
- **Multiple Categories**: Running Late, Missed Meeting, Deadline, WFH/OOO, Social, Travel
- **Flexible Tones**: Sincere, Playful, Corporate
- **Seriousness Control**: 5-level slider from very silly to very serious
- **One-Click Copy**: Copy generated emails to clipboard
- **Real-time Validation**: Form validation and error handling
- **Databricks Integration**: Uses Databricks Model Serving for LLM generation

## 📁 Project Structure

```
excuse-gen-app/
├── app.yaml                 # Databricks Apps configuration
├── requirements.txt         # Python dependencies
├── env.example             # Environment variables template
├── .gitignore              # Git ignore rules
├── README.md               # This file
├── src/
│   └── app.py              # FastAPI backend
└── public/
    └── index.html          # Single-file React frontend
```

## 🛠️ Local Development

### Prerequisites

- Python 3.8+
- pip or pipenv
- Databricks Personal Access Token
- Access to Databricks Model Serving endpoint

### Setup

1. **Clone and navigate to the project:**
   ```bash
   cd excuse-gen-app
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment:**
   ```bash
   cp env.example .env
   # Edit .env with your Databricks credentials
   ```

4. **Update .env file:**
   ```bash
   DATABRICKS_API_TOKEN=your_databricks_personal_access_token
   DATABRICKS_ENDPOINT_URL=https://dbc-32cf6ae7-cf82.staging.cloud.databricks.com/serving-endpoints/databricks-gpt-oss-120b/invocations
   ```

5. **Run the application:**
   ```bash
   python -m uvicorn src.app:app --host 0.0.0.0 --port 8000 --reload
   ```

6. **Open your browser:**
   ```
   http://localhost:8000
   ```

### Local Testing

The application includes several endpoints for testing:

- **Main App**: `http://localhost:8000/`
- **Health Check**: `http://localhost:8000/health`
- **Debug Info**: `http://localhost:8000/debug`
- **API Endpoint**: `POST http://localhost:8000/api/generate-excuse`

## 🚀 Databricks Apps Deployment

### Prerequisites

1. **Databricks CLI installed and configured:**
   ```bash
   pip install databricks-cli
   databricks configure --token
   ```

2. **App secret configured:**
   - Go to your Databricks workspace
   - Navigate to User Settings → Developer → Access Tokens
   - Create a new token and note the value
   - In your workspace, go to Apps → Secrets
   - Create a secret named `databricks_token` with your token value

3. **Databricks Apps enabled** in your workspace

### Deployment Steps

1. **Deploy the app:**
   ```bash
   databricks apps deploy excuse-gen-app --source-code-path /path/to/excuse-gen-app
   ```

2. **Access your deployed app:**
   - The app will be available at the URL provided by Databricks
   - Typically: `https://your-workspace.cloud.databricks.com/apps/your-app-id`

### Configuration

The `app.yaml` file configures:
- **Command**: Uvicorn server with proper host/port binding
- **Environment Variables**: 
  - `DATABRICKS_API_TOKEN`: From app secret
  - `DATABRICKS_ENDPOINT_URL`: Your model serving endpoint
  - `PORT`: 8000 (required for Databricks Apps)
  - `HOST`: 0.0.0.0 (required for container environments)

## 🎨 UI Components

### Form Card (Left Panel)
- **Category Dropdown**: 6 predefined categories
- **Tone Dropdown**: 3 tone options
- **Seriousness Slider**: Visual 5-level slider with indicators
- **Text Inputs**: Recipient name, sender name, ETA/when
- **Action Buttons**: Generate (primary), Clear (secondary)

### Output Card (Right Panel)
- **Placeholder State**: Helpful instructions
- **Loading State**: Animated spinner with progress text
- **Generated Content**: Subject line and formatted email body
- **Copy Button**: One-click clipboard integration
- **Error Handling**: User-friendly error messages

## 🔧 API Reference

### POST /api/generate-excuse

Generate an excuse email based on form parameters.

**Request Body:**
```json
{
  "category": "Running Late",
  "tone": "Sincere", 
  "seriousness": 3,
  "recipient_name": "Alex",
  "sender_name": "Mona",
  "eta_when": "15 minutes"
}
```

**Response:**
```json
{
  "subject": "Running Late - ETA 15 minutes",
  "body": "Dear Alex,\n\nI wanted to let you know...\n\nBest regards,\nMona",
  "success": true,
  "error": null
}
```

### Health Check Endpoints

- `GET /health` - Basic health check
- `GET /healthz` - Kubernetes-style health check
- `GET /ready` - Readiness check
- `GET /ping` - Simple ping endpoint
- `GET /metrics` - Prometheus metrics
- `GET /debug` - Environment debugging info

## 🎯 Usage Examples

### Running Late Email
- **Category**: Running Late
- **Tone**: Sincere
- **Seriousness**: 3
- **Result**: Professional apology with ETA

### Missed Meeting Email
- **Category**: Missed Meeting
- **Tone**: Corporate
- **Seriousness**: 4
- **Result**: Formal business communication

### Social Event Email
- **Category**: Social
- **Tone**: Playful
- **Seriousness**: 2
- **Result**: Casual, friendly excuse

## 🔍 Troubleshooting

### Common Issues

1. **"Databricks API token not configured"**
   - Ensure your `.env` file has the correct token
   - For Databricks Apps, verify the secret is configured

2. **"Failed to connect to Databricks"**
   - Check your endpoint URL
   - Verify network connectivity
   - Ensure the model serving endpoint is accessible

3. **"React app not found"**
   - Verify the `public/index.html` file exists
   - Check file permissions
   - Ensure the app is running on port 8000

4. **Port conflicts**
   - Databricks Apps requires port 8000
   - For local development, ensure port 8000 is available
   - Use `--port` flag to specify a different port locally

### Debug Mode

Access debug information at `/debug` endpoint:
```bash
curl http://localhost:8000/debug
```

This shows:
- Token configuration status
- Endpoint URL
- Port and host settings
- Environment information

## 🛡️ Security

- **Secrets Management**: Uses Databricks Apps secrets via `valueFrom`
- **CORS Configuration**: Properly configured for frontend-backend communication
- **Input Validation**: Pydantic models validate all inputs
- **Error Handling**: Comprehensive error handling without exposing sensitive data

## 📊 Monitoring

The application includes:
- **Request Logging**: All requests logged with method and URL
- **Health Checks**: Multiple endpoints for monitoring
- **Metrics Endpoint**: Prometheus-compatible metrics
- **Error Tracking**: Detailed error logging for debugging

## 🔄 Development Workflow

1. **Local Development**: Make changes and test locally
2. **Environment Testing**: Test with production-like environment
3. **Deploy to Databricks**: Use CLI to deploy to Databricks Apps
4. **Monitor**: Use health checks and logs to monitor deployment

## 📝 License

This project is part of the PM AI Workshop and is intended for educational purposes.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test locally and on Databricks Apps
5. Submit a pull request

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the debug endpoint output
3. Check Databricks Apps logs
4. Contact the workshop organizers

---

**Built with ❤️ for the PM AI Workshop**

