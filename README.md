# Batch Module Issue Generator

A FastAPI-based application for generating and managing batch module issues with Gmail integration and automated reporting capabilities.

## Project Structure

```
Batch-Module-Issue-Generator/
├── app/                          # Main application package
│   ├── __init__.py
│   ├── main.py                   # FastAPI application entry point
│   ├── agent/                    # AI/Agent related functionality
│   │   ├── __init__.py
│   │   └── livekit_service.py    # LiveKit integration service
│   ├── api/                      # API routes and endpoints
│   │   ├── __init__.py
│   │   └── batch.py              # Batch processing endpoints
│   ├── db/                       # Database layer
│   │   ├── __init__.py
│   │   ├── crud.py               # CRUD operations
│   │   ├── models.py             # SQLAlchemy models
│   │   └── session.py            # Database session management
│   ├── services/                 # Business logic services
│   │   ├── __init__.py
│   │   ├── batch_service.py      # Batch processing logic
│   │   └── email_service.py      # Email handling service
│   ├── templates/                # Jinja2 templates
│   │   └── report_template.j2    # Report generation template
│   ├── tests/                    # Test files
│   └── utils/                    # Utility functions
│       ├── __init__.py
│       └── logging_config.py     # Logging configuration
├── config/                       # Configuration files
│   ├── __init__.py
│   ├── gmail_credentials.json    # Gmail API credentials
│   └── token.json                # OAuth tokens
├── data/                         # Data storage directory
├── logs/                         # Application logs
│   └── app.log
├── scripts/                      # Utility scripts
│   ├── __init__.py
│   ├── gmail_auth.py             # Gmail authentication setup
│   ├── quick_fix.py              # Quick fixes and utilities
│   └── seed_sample_data.py       # Sample data seeding
├── requirements.txt              # Python dependencies
├── README.md                     # This file
└── .env                         # Environment variables (create this)
```

## Features

- **FastAPI Backend**: Modern, fast web framework with automatic API documentation
- **Database Integration**: SQLAlchemy ORM with PostgreSQL support
- **Gmail Integration**: Automated email generation and sending via Gmail API
- **Batch Processing**: Efficient batch module issue generation
- **Template System**: Jinja2 templates for customizable reports
- **Logging**: Comprehensive logging with rotation and multiple levels
- **AI Integration**: OpenAI integration for intelligent content generation
- **LiveKit Integration**: Real-time communication capabilities

## Technology Stack

- **Backend**: FastAPI, Python 3.8+
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Email**: Gmail API with OAuth2
- **Templates**: Jinja2
- **AI**: OpenAI API
- **Real-time**: LiveKit
- **Logging**: Python logging with rotation

## Prerequisites

- Python 3.8 or higher
- PostgreSQL database
- Gmail API credentials
- OpenAI API key
- LiveKit credentials (optional)

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Batch-Module-Issue-Generator
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   Create a `.env` file in the root directory:
   ```env
   # Database
   DATABASE_URL=postgresql://user:password@localhost/dbname
   
   # Gmail API
   GMAIL_CREDENTIALS_FILE=config/gmail_credentials.json
   GMAIL_TOKEN_FILE=config/token.json
   
   # OpenAI
   OPENAI_API_KEY=your_openai_api_key
   
   # Logging
   LOG_FILE=logs/app.log
   LOG_LEVEL=INFO
   LOG_CONSOLE_LEVEL=INFO
   LOG_MAX_BYTES=10485760
   LOG_BACKUP_COUNT=5
   LOG_USE_TIMED_ROTATION=false
   
   # LiveKit (optional)
   LIVEKIT_API_KEY=your_livekit_api_key
   LIVEKIT_API_SECRET=your_livekit_api_secret
   ```

5. **Set up Gmail API credentials**
   ```bash
   python scripts/gmail_auth.py
   ```

6. **Initialize database**
   ```bash
   python scripts/seed_sample_data.py
   ```

## Running the Application

1. **Start the FastAPI server**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Access the application**
   - API Documentation: http://localhost:8000/docs
   - Alternative Docs: http://localhost:8000/redoc
   - Health Check: http://localhost:8000/health

## API Endpoints

The application provides the following main endpoints:

- `POST /batch/generate` - Generate batch module issues
- `GET /batch/status/{batch_id}` - Get batch processing status
- `POST /batch/email` - Send batch reports via email
- `GET /batch/history` - Get batch processing history

## Development

### Running Tests
```bash
# Run all tests
python -m pytest app/tests/

# Run with coverage
python -m pytest --cov=app app/tests/
```

### Code Quality
```bash
# Format code
black app/

# Lint code
flake8 app/

# Type checking
mypy app/
```

## Logging

The application uses a comprehensive logging system:
- Log files are stored in `logs/app.log`
- Supports log rotation and multiple log levels
- Console and file logging are configurable
- Timed rotation is available for production use

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Check the logs in `logs/app.log`
- Review the API documentation at `/docs`
- Create an issue in the repository

## Updates

To update the application:
1. Pull the latest changes: `git pull origin main`
2. Update dependencies: `pip install -r requirements.txt`
3. Run database migrations if needed
4. Restart the application
