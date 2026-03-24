# Echo Mind Backend API

AI-powered healthcare chatbot backend with emotional intelligence, multi-language support, and comprehensive health features.

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Required credentials:
- **Gemini API Key** - Get from Google AI Studio
- **Weather API Key** - Get from OpenWeatherMap
- **API Ninjas Key** - Get from API Ninjas

### 3. Run the Server

```bash
python main.py
```

Or with uvicorn:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: `http://192.168.10.112:8000`

## 📚 API Documentation

### Main Endpoints

#### POST /chat
Main chat endpoint with AI responses
- **Parameters**: `message`, `session_id`
- **Features**: Emotional intelligence, multi-language, weather, nutrition, exercise

#### POST /chat/image
Image analysis endpoint
- **Parameters**: `file` (image), `message`, `session_id`
- **Features**: Food analysis, fitness form check, medical image analysis

#### GET /
API homepage with feature list

## 🏗️ Architecture

```
backend/
├── main.py              # FastAPI application & endpoints
├── main_simple.py       # Backup simple version
├── requirements.txt     # Python dependencies
├── .env                 # Environment variables (not in git)
├── .env.example         # Example environment file
├── .gitignore          # Git ignore rules
└── README.md           # This file
```

## 🔧 Technologies

- **FastAPI** - Modern Python web framework
- **Google Gemini AI** - AI model for chat and vision
- **OpenWeatherMap** - Weather data
- **API Ninjas** - Nutrition, exercise, calorie data

## 🌟 Features

- ✅ Emotional Intelligence & Mood Detection
- ✅ Multi-language Support (10+ Indian languages)
- ✅ Real-time Weather Information
- ✅ Nutrition Analysis & Calorie Tracking
- ✅ Exercise Recommendations
- ✅ Image Analysis (Food, Fitness, Medical)
- ✅ Session-based Memory
- ✅ Tone Adaptation (4 modes)
- ✅ Emoji Intelligence (4 levels)
- ✅ Healthcare Disclaimers & Safety

## 🔐 Security

- Environment variables for sensitive data
- CORS configuration
- Input validation
- Error handling

## 📊 Storage

Using in-memory session storage for simplicity:
- **chat_sessions** - Session-based chat history and preferences

## 🚀 Deployment

### Render.com
1. Connect your GitHub repository
2. Set environment variables in Render dashboard
3. Deploy

### Railway
1. Connect your GitHub repository
2. Add environment variables
3. Deploy

### Vercel (Serverless)
1. Install Vercel CLI: `npm i -g vercel`
2. Run: `vercel`
3. Configure environment variables

## 🆘 Troubleshooting

### API Key Errors
- Verify all API keys are set in .env
- Check for typos or extra spaces
- Ensure keys are valid and not expired

### Import Errors
- Run: `pip install -r requirements.txt`
- Check Python version (3.8+)

## 📝 Development

### Adding New Features
1. Update endpoints in `main.py`
2. Test thoroughly

## 📄 License

MIT License - Feel free to use for your projects

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📧 Support

For issues or questions:
- Check API documentation above
- Check logs for error messages
