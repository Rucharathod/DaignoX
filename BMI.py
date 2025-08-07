import streamlit as st
import requests
import json
from PIL import Image
import io
import base64

# Page configuration
st.set_page_config(
    page_title="DiagnoX - Medical AI Diagnostic Tool",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #2E86C1, #85C1E9);
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
        color: #1A252F;
    }
    .prediction-box {
        background: #F8F9FA;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #2E86C1;
        margin: 1rem 0;
        color: #1A252F;
    }
    .disease-info {
        background: #E8F6F3;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
        border-left: 4px solid #27AE60;
        color: #1A252F;
    }
    .confidence-high {
        color: #27AE60;
        font-weight: bold;
    }
    .confidence-medium {
        color: #F39C12;
        font-weight: bold;
    }
    .confidence-low {
        color: #E74C3C;
        font-weight: bold;
    }
    .disclaimer {
        background: #FDF2E9;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #E67E22;
        margin: 2rem 0;
        font-style: italic;
        color: #1A252F;
    }
</style>
""", unsafe_allow_html=True)

# Disease information dictionary
disease_info = {
    "Pneumonia": "A lung infection that inflames air sacs in one or both lungs. Symptoms include cough with phlegm, fever, chills, and breathing difficulty.",
    "Normal": "No signs of abnormality found in the lungs. The chest X-ray appears healthy with clear lung fields.",
    "COVID-19": "A respiratory illness caused by the SARS-CoV-2 virus. Can cause pneumonia-like symptoms and distinctive lung patterns on X-rays.",
    "Tuberculosis": "A bacterial infection that primarily affects the lungs. Symptoms include persistent cough, weight loss, and night sweats.",
    "Lung Cancer": "Malignant tumors in the lungs that can appear as masses or nodules on chest X-rays. Early detection is crucial for treatment.",
    "Melanoma": "A type of skin cancer that develops in melanocytes (pigment-producing cells). Often appears as an irregular, dark mole.",
    "Basal Cell Carcinoma": "The most common type of skin cancer, usually appears as a small, shiny bump or nodule on sun-exposed areas.",
    "Squamous Cell Carcinoma": "A type of skin cancer that begins in squamous cells. Often appears as a red, scaly patch or raised bump.",
    "Actinic Keratosis": "Precancerous skin lesions caused by sun damage. Appears as rough, scaly patches that may progress to skin cancer.",
    "Benign Keratosis": "Non-cancerous skin growths that are generally harmless. Common in older adults and often pigmented.",
    "Dermatofibroma": "Benign skin nodules that are firm and usually brown or red. Common on legs and arms, generally harmless.",
    "Nevus": "A benign mole or birthmark. Most are harmless but should be monitored for changes in size, color, or shape.",
    "Seborrheic Keratosis": "Benign, waxy skin growths that appear with age. Often brown or black and have a 'stuck-on' appearance.",
    "Eczema": "A skin condition causing red, itchy, and inflamed patches. Common in children but can occur at any age.",
    "Psoriasis": "An autoimmune skin condition causing red, scaly patches. Often affects elbows, knees, and scalp.",
    "Acne": "A common skin condition causing pimples, blackheads, and whiteheads. Most common during adolescence.",
    "Rosacea": "A chronic skin condition causing redness and visible blood vessels, typically on the face.",
    "Vitiligo": "A condition causing loss of skin pigmentation, resulting in white patches on the skin.",
    "Fungal Infection": "Skin infections caused by fungi, often appearing as red, scaly, or itchy patches.",
    "Herpes": "Viral infection causing painful blisters or sores, commonly around the mouth or genital area."
}

def create_logo():
    """Create a simple text-based logo for DiagnoX"""
    st.markdown("""
    <div class="main-header">
        <h1 style="color: #1A252F; margin: 0; font-size: 2.5rem;">
            🧠 DiagnoX
        </h1>
        <p style="color: #2C3E50; margin: 0; font-size: 1.2rem;">
            AI-Powered Medical Image Analysis
        </p>
    </div>
    """, unsafe_allow_html=True)

def get_confidence_class(confidence):
    """Return CSS class based on confidence level"""
    if confidence >= 0.8:
        return "confidence-high"
    elif confidence >= 0.6:
        return "confidence-medium"
    else:
        return "confidence-low"

def detect_image_type(image):
    """
    Simple image type detection based on image characteristics
    This is a placeholder - in reality, you'd use ML models or image analysis
    """
    # Convert to RGB if needed
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    # Get image dimensions
    width, height = image.size
    
    # Simple heuristic: X-rays are typically more square-ish and darker
    # Skin images are typically more varied in color
    # This is a simplified approach - real implementation would use ML
    
    # For demo purposes, we'll return both as options
    return "unknown"

def call_roboflow_api(image, image_type, api_key):
    """
    Call Roboflow API for image classification
    This is a placeholder function - you'll need to replace with actual API calls
    """
    # Convert image to base64
    buffered = io.BytesIO()
    image.save(buffered, format="JPEG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    
    # Placeholder API endpoints (replace with your actual Roboflow endpoints)
    if image_type == "X-ray":
        api_url = "https://detect.roboflow.com/chest-xray-model/1"
    else:  # Skin
        api_url = "https://detect.roboflow.com/skin-disease-model/1"
    
    # Placeholder response (replace with actual API call)
    # In real implementation, you would make the API call like this:
    # response = requests.post(api_url, 
    #                         files={"file": ("image.jpg", buffered.getvalue(), "image/jpeg")},
    #                         params={"api_key": api_key})
    
    # Mock response for demonstration
    if image_type == "X-ray":
        mock_response = {
            "predictions": [
                {
                    "class": "Pneumonia",
                    "confidence": 0.8542,
                    "detection_id": "abc123"
                }
            ],
            "image": {
                "width": image.width,
                "height": image.height
            }
        }
    else:
        mock_response = {
            "predictions": [
                {
                    "class": "Melanoma",
                    "confidence": 0.7234,
                    "detection_id": "def456"
                }
            ],
            "image": {
                "width": image.width,
                "height": image.height
            }
        }
    
    return mock_response

def main():
    create_logo()
    
    # Sidebar for API configuration
    st.sidebar.header("⚙️ Configuration")
    api_key = st.sidebar.text_input("Roboflow API Key", type="password", 
                                   help="Enter your Roboflow API key")
    
    if not api_key:
        st.sidebar.warning("Please enter your Roboflow API key to use the prediction feature.")
    
    # Main content
    st.header("📤 Upload Medical Image")
    
    # File uploader
    uploaded_file = st.file_uploader(
        "Choose a medical image file",
        type=['png', 'jpg', 'jpeg', 'tiff', 'bmp'],
        help="Upload a chest X-ray or skin image for AI analysis"
    )
    
    if uploaded_file is not None:
        # Load and display image
        image = Image.open(uploaded_file)
        
        # Create columns for layout
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("📋 Uploaded Image")
            st.image(image, caption="Uploaded medical image", use_column_width=True)
            
            # Image info
            st.write(f"**Image size:** {image.size}")
            st.write(f"**Image mode:** {image.mode}")
            st.write(f"**File size:** {uploaded_file.size} bytes")
        
        with col2:
            st.subheader("🔍 Image Analysis")
            
            # Image type selection
            detected_type = detect_image_type(image)
            image_type = st.selectbox(
                "Select image type:",
                ["X-ray", "Skin"],
                help="Choose the type of medical image for appropriate AI model selection"
            )
            
            # Prediction button
            if st.button("🚀 Analyze Image", type="primary"):
                if not api_key:
                    st.error("Please enter your Roboflow API key in the sidebar.")
                else:
                    with st.spinner("Analyzing image with AI..."):
                        try:
                            # Call API
                            response = call_roboflow_api(image, image_type, api_key)
                            
                            # Display results
                            if response and "predictions" in response and response["predictions"]:
                                prediction = response["predictions"][0]
                                disease_name = prediction["class"]
                                confidence = prediction["confidence"]
                                
                                # Main prediction display
                                st.markdown(f"""
                                <div class="prediction-box">
                                    <h3>🧠 AI Prediction Results</h3>
                                    <p><strong>Disease:</strong> {disease_name}</p>
                                    <p><strong>Confidence:</strong> <span class="{get_confidence_class(confidence)}">{confidence:.2%}</span></p>
                                </div>
                                """, unsafe_allow_html=True)
                                
                                # Disease information
                                if disease_name in disease_info:
                                    st.markdown(f"""
                                    <div class="disease-info">
                                        <h4>🩺 About {disease_name}</h4>
                                        <p>{disease_info[disease_name]}</p>
                                    </div>
                                    """, unsafe_allow_html=True)
                                
                                # Expandable JSON response
                                with st.expander("📊 Full API Response"):
                                    st.json(response)
                                
                            else:
                                st.error("No predictions found. Please try with a different image.")
                                
                        except Exception as e:
                            st.error(f"Error during analysis: {str(e)}")
                            st.info("Note: This is a demo with mock responses. Replace with actual Roboflow API calls.")
    
    # Disclaimer
    st.markdown("""
    <div class="disclaimer">
        <h4>⚠️ Important Disclaimer</h4>
        <p>This tool is for <strong>educational and demonstration purposes only</strong>. 
        It should not be used for actual medical diagnosis or treatment decisions. 
        Always consult with qualified healthcare professionals for medical advice.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #2C3E50;">
        <p>DiagnoX v1.0 | Built with Streamlit & Roboflow AI</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()