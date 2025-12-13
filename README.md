# Salone Speaks 🏛️

A citizen-government communication platform for Sierra Leone, powered by AI. Connect citizens with policymakers through multimodal input (text, voice, images) and receive intelligent responses in both English and Krio.

## Features

### 🤖 AI-Powered Civic Assistant
- **Multimodal Input**: Process text, voice, and images from citizens
- **Intelligent Categorization**: Automatically categorize issues (health, water, roads, education, etc.)
- **Bilingual Support**: Respond in English and Krio based on user preference
- **Context-Aware Responses**: Maintain conversation history and provide relevant civic information

### 📊 Modern Dashboard
- **Real-time Analytics**: Live statistics on citizen issues and response times
- **Interactive Maps**: Visualize issue locations across Sierra Leone
- **Advanced Filtering**: Filter by category, region, priority, and time period
- **Responsive Design**: Modern React-like UI with smooth animations
- **Dark Mode Support**: Automatic dark/light theme switching

### 🔧 Technical Stack
- **AI Models**: Google Gemini 1.5 Flash for all AI operations (LLM, STT, TTS, image analysis)
- **Framework**: LangChain + LangGraph for AI workflows
- **UI**: Chainlit with custom CSS/JS for modern dashboard
- **Memory**: Qdrant vector database for conversation history
- **Storage**: Supabase for structured issue data
- **Communication**: WhatsApp Business API integration

## Quick Start

### Prerequisites
- Python 3.12+
- Google Cloud API key (for Gemini)
- Qdrant instance (cloud or local)
- WhatsApp Business API credentials (optional)

### Installation

1. **Clone and setup**:
   ```bash
   git clone <repository-url>
   cd salone-speaks
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   # or
   pip install -e .
   ```

3. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

4. **Run the dashboard**:
   ```bash
   # Dashboard only
   python -m chainlit run src/ai_companion/interfaces/chainlit/app.py --port 8000

   # Full system (WhatsApp + Dashboard)
   python run.py
   ```

5. **Access the dashboard**:
   Open http://localhost:8000 in your browser

## Configuration

### Environment Variables (.env)

```env
# Required
GOOGLE_API_KEY=your_google_api_key

# Optional - for full functionality
WHATSAPP_TOKEN=your_whatsapp_token
WHATSAPP_PHONE_NUMBER_ID=your_phone_number_id
QDRANT_API_KEY=your_qdrant_key
QDRANT_URL=your_qdrant_url
SUPABASE_URL=your_supabase_url
SUPABASE_ANON_KEY=your_supabase_key
```

### Dashboard Customization

The dashboard UI can be customized through:
- `public/dashboard.css` - Modern styling with CSS variables
- `public/dashboard.js` - Interactive features and real-time updates
- `.chainlit/config.toml` - Chainlit configuration

## Architecture

```
src/ai_companion/
├── core/                 # Core AI functionality
│   ├── prompts.py       # Civic prompts for Wurie AI
│   ├── prompts.py       # AI character and response logic
│   └── schedules.py     # Operational modes
├── graph/               # LangGraph workflow
│   ├── nodes.py         # Workflow nodes
│   ├── edges.py         # Workflow transitions
│   └── state.py         # Application state
├── interfaces/          # External interfaces
│   ├── chainlit/        # Dashboard interface
│   └── whatsapp/        # WhatsApp integration
├── modules/             # AI modules
│   ├── speech/          # STT/TTS with Gemini
│   ├── image/           # Image analysis with Gemini
│   └── memory/          # Long-term memory management
└── settings.py          # Configuration management
```

## Development

### Running Tests
```bash
pytest
```

### Code Quality
```bash
# Format code
black src/
isort src/

# Lint code
flake8 src/
mypy src/
```

### Building Documentation
```bash
mkdocs build
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue on GitHub
- Contact the development team

---

**Built with ❤️ for Sierra Leone's digital transformation**