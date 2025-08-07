import streamlit as st
import requests
import json
from PIL import Image, ImageFilter, ImageEnhance
import io
import base64
import numpy as np
import cv2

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
    .disclaimer {
        background: #FDF2E9;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #E67E22;
        margin: 2rem 0;
        font-style: italic;
        color: #1A252F;
    }
    .heatmap-container {
        background: #F8F9FA;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #E74C3C;
        margin: 1rem 0;
        color: #1A252F;
    }
    .heatmap-legend {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-top: 1rem;
        padding: 0.5rem;
        background: #FFFFFF;
        border-radius: 5px;
        border: 1px solid #E0E0E0;
    }
    .legend-item {
        display: flex;
        align-items: center;
        font-size: 0.9rem;
        color: #2C3E50;
    }
    .legend-color {
        width: 20px;
        height: 20px;
        border-radius: 3px;
        margin-right: 5px;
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

def generate_heatmap(image, disease_name, confidence):
    """
    Generate a thermal/infrared-style heatmap showing disease criticality areas
    """
    # Convert PIL image to numpy array
    img_array = np.array(image)
    
    # Convert to grayscale for processing
    if len(img_array.shape) == 3:
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
    else:
        gray = img_array
    
    # Create different heatmap patterns based on disease type
    if disease_name.lower() in ['melanoma', 'basal cell carcinoma', 'squamous cell carcinoma']:
        # For skin cancers, focus on darker/irregular areas
        heatmap = create_cancer_heatmap(gray, confidence)
    elif disease_name.lower() in ['eczema', 'psoriasis', 'dermatitis']:
        # For inflammatory conditions, focus on red/inflamed areas
        heatmap = create_inflammatory_heatmap(img_array, confidence)
    elif disease_name.lower() in ['acne', 'rosacea']:
        # For acne/rosacea, focus on red spots and texture
        heatmap = create_acne_heatmap(img_array, confidence)
    else:
        # Generic heatmap for other conditions
        heatmap = create_generic_heatmap(gray, confidence)
    
    # Apply thermal colormap
    heatmap_colored = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)
    
    # Convert back to PIL
    heatmap_pil = Image.fromarray(cv2.cvtColor(heatmap_colored, cv2.COLOR_BGR2RGB))
    
    # Blend with original image for overlay effect
    overlay = Image.blend(image.convert('RGB'), heatmap_pil, alpha=0.4)
    
def get_confidence_class(confidence):
    """Return CSS class based on confidence level"""
    if confidence >= 0.8:
        return "confidence-high"
    elif confidence >= 0.6:
        return "confidence-medium"
    else:
        return "confidence-low"

def create_cancer_heatmap(gray, confidence):
    """Create heatmap for skin cancer detection"""
    # Detect edges and dark regions
    edges = cv2.Canny(gray, 50, 150)
    
    # Find dark regions (potential melanoma areas)
    dark_regions = cv2.threshold(gray, 100, 255, cv2.THRESH_BINARY_INV)[1]
    
    # Combine features
    combined = cv2.addWeighted(edges, 0.6, dark_regions, 0.4, 0)
    
    # Apply Gaussian blur for smooth heatmap
    heatmap = cv2.GaussianBlur(combined, (15, 15), 0)
    
    # Scale by confidence
    heatmap = (heatmap * confidence).astype(np.uint8)
    
    return heatmap

def create_inflammatory_heatmap(img_array, confidence):
    """Create heatmap for inflammatory skin conditions"""
    # Extract red channel (inflammation indicator)
    red_channel = img_array[:, :, 0] if len(img_array.shape) == 3 else img_array
    
    # Threshold for red areas
    red_threshold = cv2.threshold(red_channel, 120, 255, cv2.THRESH_BINARY)[1]
    
    # Apply morphological operations to connect nearby regions
    kernel = np.ones((5, 5), np.uint8)
    red_regions = cv2.morphologyEx(red_threshold, cv2.MORPH_CLOSE, kernel)
    
    # Smooth the heatmap
    heatmap = cv2.GaussianBlur(red_regions, (11, 11), 0)
    
    # Scale by confidence
    heatmap = (heatmap * confidence).astype(np.uint8)
    
    return heatmap

def create_acne_heatmap(img_array, confidence):
    """Create heatmap for acne and similar conditions"""
    # Convert to HSV for better color detection
    hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)
    
    # Define range for red/pink colors (acne)
    lower_red1 = np.array([0, 50, 50])
    upper_red1 = np.array([10, 255, 255])
    lower_red2 = np.array([160, 50, 50])
    upper_red2 = np.array([180, 255, 255])
    
    # Create masks for red areas
    mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
    mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
    red_mask = cv2.bitwise_or(mask1, mask2)
    
    # Apply Gaussian blur
    heatmap = cv2.GaussianBlur(red_mask, (9, 9), 0)
    
    # Scale by confidence
    heatmap = (heatmap * confidence).astype(np.uint8)
    
    return heatmap

def create_generic_heatmap(gray, confidence):
    """Create generic heatmap for other conditions"""
    # Use edge detection and texture analysis
    edges = cv2.Canny(gray, 30, 100)
    
    # Apply Gaussian blur
    heatmap = cv2.GaussianBlur(edges, (13, 13), 0)
    
    # Scale by confidence
    heatmap = (heatmap * confidence).astype(np.uint8)
    
    return heatmap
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
                                
                                # Generate and display heatmap for skin images
                                if image_type == "Skin":
                                    st.markdown(f"""
                                    <div class="heatmap-container">
                                        <h3>🌡️ Thermal Analysis - Disease Criticality Map</h3>
                                        <p>Red/Yellow areas indicate higher disease criticality based on AI analysis</p>
                                    </div>
                                    """, unsafe_allow_html=True)
                                    
                                    # Generate heatmap
                                    heatmap_img, overlay_img = generate_heatmap(image, disease_name, confidence)
                                    
                                    # Display heatmap images
                                    col_heat1, col_heat2 = st.columns(2)
                                    
                                    with col_heat1:
                                        st.subheader("🔥 Thermal Heatmap")
                                        st.image(heatmap_img, caption="Critical areas highlighted", use_column_width=True)
                                    
                                    with col_heat2:
                                        st.subheader("🖼️ Overlay View")
                                        st.image(overlay_img, caption="Heatmap overlaid on original", use_column_width=True)
                                    
                                    # Heatmap legend
                                    st.markdown("""
                                    <div class="heatmap-legend">
                                        <div class="legend-item">
                                            <div class="legend-color" style="background: #000080;"></div>
                                            <span>Low Risk</span>
                                        </div>
                                        <div class="legend-item">
                                            <div class="legend-color" style="background: #0000FF;"></div>
                                            <span>Mild</span>
                                        </div>
                                        <div class="legend-item">
                                            <div class="legend-color" style="background: #00FFFF;"></div>
                                            <span>Moderate</span>
                                        </div>
                                        <div class="legend-item">
                                            <div class="legend-color" style="background: #00FF00;"></div>
                                            <span>Elevated</span>
                                        </div>
                                        <div class="legend-item">
                                            <div class="legend-color" style="background: #FFFF00;"></div>
                                            <span>High</span>
                                        </div>
                                        <div class="legend-item">
                                            <div class="legend-color" style="background: #FF0000;"></div>
                                            <span>Critical</span>
                                        </div>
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