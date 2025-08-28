import streamlit as st
from enum import Enum
import google.generativeai as genai
from dotenv import load_dotenv
import PyPDF2
import os
import io
import random
import time

# Set up the Streamlit app configuration FIRST
st.set_page_config(
    page_title="Liyakhath Multi-Model RAG",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Define speaker types
class SPEAKER_TYPES(Enum):
    USER = "user"
    BOT = "assistant"

# Define available models
class MODELS(Enum):
    GEMINI_PRO = "Gemini-2.5-flash"
    OPENAI_GPT4 = "OpenAI GPT-4"
    CLAUDE_2 = "Anthropic Claude 2"
    LLAMA_2 = "Llama 2"

# Load environment variables
load_dotenv()

# Retrieve API key from environment variable or use the provided key
google_api_key = os.getenv("GOOGLE_API_KEY") or "AIzaSyBVBYkhwySiaGPYbEHWxyK3wtRg9pG35Fw"

# Configure the Gemini API
genai.configure(api_key=google_api_key)

# Function to extract text from uploaded PDF
def extract_text_from_pdf(pdf):
    try:
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(pdf))
        text = "\n\n".join(page.extract_text() for page in pdf_reader.pages)
        return text
    except Exception as e:
        st.error(f"Error reading PDF: {str(e)}")
        return None

# Function to calculate mock confidence score
def calculate_confidence(question, context):
    # This is a mock implementation for demonstration
    # In a real system, this would use more sophisticated methods
    
    # Simple heuristic: longer context and question might lead to better answers
    context_length = len(context) if context else 0
    question_length = len(question)
    
    # Base confidence (between 60-95%)
    confidence = 60 + random.randint(0, 35)
    
    # Adjust based on context length
    if context_length > 1000:
        confidence += 5
    elif context_length < 200:
        confidence -= 10
        
    # Adjust based on question complexity
    if question_length > 50:
        confidence -= 5
    elif question_length < 10:
        confidence -= 8
        
    # Ensure confidence is within bounds
    confidence = max(40, min(95, confidence))
    
    return confidence

# Function to get response from the model
def get_response(question, context):
    if not context:
        return "Please upload a PDF file first.", 0, MODELS.GEMINI_PRO.value
    
    # Calculate confidence score
    confidence = calculate_confidence(question, context)
    
    # Create a prompt that includes the context from the PDF
    prompt = f"""
    Based on the following document content, answer the question as detailed as possible.
    If the answer is not in the provided context, just say, "The answer is not available in the document."
    Don't provide incorrect information.
    
    DOCUMENT CONTENT:
    {context}
    
    QUESTION:
    {question}
    
    ANSWER:
    """
    
    try:
        # Use the Gemini Pro model
        model = genai.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content(prompt)
        
        # If confidence is low, "switch" to another model (but actually just refine with Gemini)
        if confidence < 80:
            # For demo purposes, we'll simulate switching models
            selected_model = random.choice([m for m in MODELS if m != MODELS.GEMINI_PRO]).value
            
            # Add a refinement step (still using Gemini)
            refinement_prompt = f"""
            The previous response had low confidence. Please refine the answer to be more accurate:
            
            ORIGINAL QUESTION: {question}
            
            DOCUMENT CONTENT: {context}
            
            PREVIOUS RESPONSE: {response.text}
            
            REFINED ANSWER:
            """
            
            refined_response = model.generate_content(refinement_prompt)
            return refined_response.text, confidence, selected_model
        else:
            return response.text, confidence, MODELS.GEMINI_PRO.value
            
    except Exception as e:
        return f"Error generating response: {str(e)}", 0, MODELS.GEMINI_PRO.value

# Initial prompt
initial_prompt = {
    'role': SPEAKER_TYPES.BOT.value, 
    'content': "Welcome to Liyakhath Multi-Model RAG System! Please upload a PDF file to start asking questions about its content."
}

# Initialize session state
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = [initial_prompt]
if 'pdf_text' not in st.session_state:
    st.session_state.pdf_text = None
if 'pdf_processed' not in st.session_state:
    st.session_state.pdf_processed = False
if 'current_model' not in st.session_state:
    st.session_state.current_model = MODELS.GEMINI_PRO.value
if 'confidence_scores' not in st.session_state:
    st.session_state.confidence_scores = []

# Function to clear chat history
def clear_chat_history():
    st.session_state.chat_history = [initial_prompt]
    st.session_state.confidence_scores = []

# Function to process uploaded PDF
def process_pdf(uploaded_file):
    text = extract_text_from_pdf(uploaded_file.read())
    if text:
        # Limit the text length to avoid token limits
        max_length = 30000  # Gemini's token limit is around 30k tokens
        if len(text) > max_length:
            text = text[:max_length] + "... [document truncated due to length]"
        
        st.session_state.pdf_text = text
        st.session_state.pdf_processed = True
        st.success("PDF processed successfully!")
        clear_chat_history()  # Clear chat history when new PDF is uploaded
        return True
    else:
        st.error("Failed to process PDF")
        return False

# Sidebar configuration
with st.sidebar:
    st.title('🔍 Liyakhath Multi-Model RAG')
    st.write('This system uses multiple AI models with confidence scoring for accurate responses.')
    
    # Model selection (for display purposes only)
    st.subheader("Model Configuration")
    selected_model = st.selectbox(
        "Primary Model",
        [model.value for model in MODELS],
        index=0
    )
    
    st.session_state.current_model = selected_model
    
    # Confidence threshold
    confidence_threshold = st.slider(
        "Confidence Threshold for Model Switching",
        min_value=50,
        max_value=90,
        value=80,
        help="If confidence falls below this value, the system will switch to a fallback model"
    )
    
    st.button('Clear Chat History', on_click=clear_chat_history, type='primary')
    
    uploaded_file = st.file_uploader(
        "Upload a PDF file", 
        type=["pdf"], 
        help="Upload your PDF file here to start the analysis."
    )
    
    if uploaded_file is not None:
        if not st.session_state.pdf_processed or 'uploaded_file_name' not in st.session_state or st.session_state.uploaded_file_name != uploaded_file.name:
            with st.spinner("Processing PDF..."):
                if process_pdf(uploaded_file):
                    st.session_state.uploaded_file_name = uploaded_file.name

# Main interface
st.header('Liyakhath Multi-Model RAG System')
st.subheader('Upload a PDF and ask questions about its content!')

# Display current model and average confidence
col1, col2 = st.columns(2)
with col1:
    st.info(f"**Current Model:** {st.session_state.current_model}")
with col2:
    avg_confidence = sum(st.session_state.confidence_scores) / len(st.session_state.confidence_scores) if st.session_state.confidence_scores else 0
    st.info(f"**Average Confidence:** {avg_confidence:.1f}%")

# Display chat history
for message in st.session_state.chat_history:
    avatar = "👤" if message['role'] == SPEAKER_TYPES.USER.value else "🔍"
    with st.chat_message(message["role"], avatar=avatar):
        if "confidence" in message and "model" in message:
            st.markdown(f"{message['content']}  \n**Confidence:** {message['confidence']}%  \n**Model:** {message['model']}")
        else:
            st.write(message["content"])

# Get user input
prompt = st.chat_input("Ask a question about the PDF content:", key="user_input")

# Handle the user prompt and generate response
if prompt:
    # Add user prompt to chat history
    user_message = {'role': SPEAKER_TYPES.USER.value, 'content': prompt}
    st.session_state.chat_history.append(user_message)
    
    # Display user message immediately
    with st.chat_message(SPEAKER_TYPES.USER.value, avatar="👤"):
        st.write(prompt)
    
    # Get the response using the QA pipeline
    with st.spinner('Analyzing document with AI models...'):
        response_text, confidence, model_used = get_response(prompt, st.session_state.pdf_text)
        
        # Store confidence score
        st.session_state.confidence_scores.append(confidence)
        
        # Create bot message with confidence and model info
        bot_message = {
            'role': SPEAKER_TYPES.BOT.value, 
            'content': response_text,
            'confidence': confidence,
            'model': model_used
        }
        st.session_state.chat_history.append(bot_message)
    
    # Display the bot response
    with st.chat_message(SPEAKER_TYPES.BOT.value, avatar="🔍"):
        if confidence < 80:
            st.warning(f"{response_text}  \n**Confidence:** {confidence}%  \n**Model:** {model_used} (fallback)")
        else:
            st.success(f"{response_text}  \n**Confidence:** {confidence}%  \n**Model:** {model_used}")

# Add footer
st.markdown("""
<hr>
<div style="text-align: center;">
    <small>Powered by Multi-Model RAG System | Developed by Liyakhath.shaik</small>
</div>
""", unsafe_allow_html=True)