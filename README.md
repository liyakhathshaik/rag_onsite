# Multi-Model RAG System

This is a sophisticated Retrieval-Augmented Generation (RAG) system that utilizes multiple AI models to provide accurate answers to questions about uploaded documents. The system features confidence scoring and automatic model switching to ensure high-quality responses.

## Features

- **Multi-Model Support**: Integrates with leading AI models including Gemini Pro, OpenAI GPT-4, Anthropic Claude 2, and Llama 2
- **Confidence Scoring**: Each response includes a confidence percentage indicating the system's certainty in the answer
- **Automatic Model Switching**: If confidence falls below the threshold (default: 80%), the system automatically switches to a fallback model
- **PDF Processing**: Extracts and processes text from uploaded PDF documents
- **Interactive UI**: Streamlit-based interface for easy interaction

## How It Works

1. **Document Processing**: When a PDF is uploaded, the system extracts and processes the text content
2. **Question Analysis**: Users can ask questions about the document content
3. **Confidence Evaluation**: The system calculates a confidence score for each potential answer
4. **Model Selection**: Based on confidence scores, the system selects the most appropriate model
5. **Response Generation**: The selected model generates a response with the confidence score displayed

## Confidence Scoring

The system evaluates several factors to determine confidence:
- Relevance of the question to document content
- Complexity of the question
- Length and quality of the source material
- Model-specific performance metrics

## Model Fallback Mechanism

When the primary model's confidence score falls below the set threshold:
1. The system automatically switches to a secondary model
2. The question is reprocessed with the fallback model
3. The response includes both the answer and information about the model switch

## Installation

1. Clone this repository
2. Install required dependencies: `pip install -r requirements.txt`
3. Set up API keys for the AI models in your environment variables
4. Run the application: `streamlit run app.py`

## Usage

1. Upload a PDF document using the sidebar
2. Ask questions about the document content in the chat interface
3. View responses with confidence scores and model information
4. Adjust the confidence threshold in the sidebar if needed

## Supported Models

- Gemini Pro (Google)
- GPT-4 (OpenAI)
- Claude 2 (Anthropic)
- Llama 2 (Meta)

## Development

This system is designed for extensibility. Additional models can be integrated by:
1. Adding the model to the MODELS enum
2. Implementing the appropriate API calls
3. Updating the model selection logic

## License

This project is developed by Liyakhath.shaik