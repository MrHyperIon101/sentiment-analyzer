# AI Sentiment Analyzer

A full-stack AI-powered sentiment analysis application with Python backend and React frontend.

## Features

- **Real-time sentiment analysis** using Hugging Face Transformers
- **Batch processing** for multiple texts
- **Interactive dashboard** with visualizations
- **MongoDB integration** for data persistence
- **Beautiful UI** with Lucide React icons and Framer Motion animations
- **Responsive design** with Tailwind CSS

## Technology Stack

### Backend
- Python 3.8+
- Flask (REST API)
- Hugging Face Transformers (AI/ML)
- PyTorch
- MongoDB (Database)
- CORS support

### Frontend
- React 18 with TypeScript
- Node.js
- Tailwind CSS (Styling)
- Framer Motion (Animations)
- Lucide React (Icons)
- Recharts (Data Visualization)
- Axios (HTTP Client)

## Setup Instructions

### Prerequisites
- Python 3.8 or higher
- Node.js 16 or higher
- MongoDB (local or cloud)
- Git

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   source venv/bin/activate  # macOS/Linux
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure environment variables:
   - Copy `.env.example` to `.env`
   - Update MongoDB URI and other settings

5. Start the Flask server:
   ```bash
   python app.py
   ```

The backend will be available at `http://localhost:5000`

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm start
   ```

The frontend will be available at `http://localhost:3000`

### MongoDB Setup

1. Install MongoDB locally or use MongoDB Atlas
2. Create a database named `sentiment_analyzer`
3. Update the MongoDB URI in the backend `.env` file

## API Endpoints

### Health Check
- `GET /` - API status and available endpoints
- `GET /api/health` - Health check with database status

### Sentiment Analysis
- `POST /api/analyze` - Analyze single text
- `POST /api/analyze/batch` - Analyze multiple texts

### Data Retrieval
- `GET /api/analyses` - Get all analyses (with pagination)
- `GET /api/stats` - Get sentiment statistics

## Usage

### Single Text Analysis
1. Go to the "Sentiment Analyzer" tab
2. Enter your text in the input field
3. Click "Analyze Sentiment" or press Enter
4. View the result with sentiment, confidence score, and visualization

### Batch Analysis
1. Go to the "Batch Analysis" tab
2. Add multiple texts manually or upload a file
3. Click "Analyze Batch"
4. Download results as CSV or view detailed breakdown

### Dashboard
1. Go to the "Dashboard" tab
2. View overall statistics and trends
3. Browse recent analyses with filtering options
4. Explore interactive charts and visualizations

## Model Information

The application uses the `cardiffnlp/twitter-roberta-base-sentiment-latest` model from Hugging Face, which is specifically fine-tuned for sentiment analysis on social media text.

### Sentiment Categories
- **Positive**: Optimistic, happy, satisfied expressions
- **Negative**: Pessimistic, sad, frustrated expressions  
- **Neutral**: Factual, objective, or mixed expressions

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support or questions, please open an issue on the GitHub repository.

## Acknowledgments

- Hugging Face for the pre-trained sentiment analysis model
- The React and Python communities for excellent documentation
- All contributors and users of this project
