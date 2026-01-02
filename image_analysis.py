import os
import streamlit as st
from PIL import Image
import base64
import io
from datetime import datetime
from typing import Optional, Dict, List
from translations import get_text

try:
    from google import genai
    from google.genai import types
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

class ImageAnalysis:
    def __init__(self):
        """Initialize the image analysis module with Gemini API."""
        if GEMINI_AVAILABLE:
            self.client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
            self.model = "gemini-2.5-pro"
        else:
            self.client = None
            self.model = None
        
        # Initialize session state for image analysis
        if 'image_analysis_history' not in st.session_state:
            st.session_state.image_analysis_history = []
    
    def analyze_image_emotion(self, image: Image.Image, language: str = 'en') -> Dict:
        """
        Analyze emotions and mental state from uploaded image.
        
        Args:
            image: PIL Image object
            language: 'en' for English, 'hi' for Hindi
            
        Returns:
            Dictionary containing analysis results
        """
        try:
            if not self.client or not GEMINI_AVAILABLE:
                return self._get_fallback_analysis(language)
            
            # Convert PIL image to bytes
            img_bytes = io.BytesIO()
            image.save(img_bytes, format='JPEG')
            img_bytes = img_bytes.getvalue()
            
            # Create prompt based on language
            if language == 'hi':
                prompt = """इस तस्वीर का विश्लेषण करें और बताएं:

1. व्यक्ति की भावनात्मक स्थिति (खुश, उदास, चिंतित, गुस्सा, शांत, आदि)
2. मूड का स्तर 1-10 पर (1=बहुत परेशान, 10=बहुत खुश)
3. चेहरे के भाव से दिखने वाले संकेत
4. कोई चिंता या तनाव के लक्षण
5. मानसिक स्वास्थ्य के दृष्टिकोण से सुझाव

कृपया संवेदनशील और सहायक तरीके से जवाब दें। यदि व्यक्ति परेशान दिख रहा है तो उत्साहजनक शब्द भी दें।"""
            else:
                prompt = """Analyze this image and provide insights about:

1. The person's emotional state (happy, sad, anxious, angry, calm, etc.)
2. Mood level on a scale of 1-10 (1=very distressed, 10=very happy)
3. Facial expressions and body language indicators
4. Any signs of stress, anxiety, or emotional distress
5. Mental health perspective and supportive suggestions

Please respond in a compassionate and supportive manner. If the person appears distressed, include encouraging words."""
            
            # Generate analysis using Gemini
            response = self.client.models.generate_content(
                model=self.model,
                contents=[
                    types.Part.from_bytes(
                        data=img_bytes,
                        mime_type="image/jpeg",
                    ),
                    prompt
                ]
            )
            
            analysis_text = response.text if response.text else self._get_fallback_analysis(language)
            
            # Extract mood level from analysis (simplified approach)
            mood_level = self._extract_mood_level(analysis_text)
            
            # Store analysis in history
            analysis_data = {
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'analysis': analysis_text,
                'mood_level': mood_level,
                'language': language
            }
            
            st.session_state.image_analysis_history.append(analysis_data)
            
            return analysis_data
            
        except Exception as e:
            print(f"Error analyzing image: {e}")
            return self._get_fallback_analysis(language)
    
    def _extract_mood_level(self, analysis_text: str) -> int:
        """Extract mood level from analysis text."""
        try:
            # Look for numbers between 1-10 in the analysis
            import re
            
            # Find patterns like "5/10", "level 7", "7 out of 10", etc.
            patterns = [
                r'(\d+)/10',
                r'level (\d+)',
                r'(\d+) out of 10',
                r'scale (\d+)',
                r'mood[:\s]*(\d+)',
                r'(\d+)[/\s]*पर',  # Hindi pattern
                r'स्तर[:\s]*(\d+)'  # Hindi pattern
            ]
            
            for pattern in patterns:
                matches = re.findall(pattern, analysis_text.lower())
                if matches:
                    mood = int(matches[0])
                    if 1 <= mood <= 10:
                        return mood
            
            # Fallback: analyze keywords
            text_lower = analysis_text.lower()
            if any(word in text_lower for word in ['very sad', 'depressed', 'devastated', 'trauma', 'बहुत दुखी', 'उदास']):
                return 1
            elif any(word in text_lower for word in ['sad', 'upset', 'anxious', 'worried', 'परेशान', 'चिंतित']):
                return 3
            elif any(word in text_lower for word in ['neutral', 'calm', 'okay', 'fine', 'शांत', 'ठीक']):
                return 5
            elif any(word in text_lower for word in ['happy', 'good', 'cheerful', 'खुश', 'अच्छा']):
                return 7
            elif any(word in text_lower for word in ['very happy', 'joyful', 'ecstatic', 'बहुत खुश', 'खुशी']):
                return 9
            
            return 5  # Default neutral
            
        except Exception:
            return 5
    
    def _get_fallback_analysis(self, language: str) -> Dict:
        """Provide fallback analysis when API fails."""
        if language == 'hi':
            analysis_text = """तकनीकी समस्या के कारण तस्वीर का पूरा विश्लेषण नहीं हो सका। 
            फिर भी, आपने अपनी तस्वीर साझा करने का साहस दिखाया है, जो एक सकारात्मक कदम है।
            
            कुछ सामान्य सुझाव:
            - अपनी भावनाओं को महसूस करना और स्वीकार करना महत्वपूर्ण है
            - गहरी सांस लें और खुद के साथ दयालु रहें  
            - यदि आप परेशान हैं तो किसी विश्वसनीय व्यक्ति से बात करें
            
            आप अकेले नहीं हैं। 💙"""
        else:
            analysis_text = """Due to technical limitations, I couldn't analyze your image completely.
            However, sharing your photo shows courage and openness, which is a positive step.
            
            Some general supportive thoughts:
            - It's important to acknowledge and accept your feelings
            - Take deep breaths and be kind to yourself
            - If you're struggling, reach out to someone you trust
            
            Remember, you're not alone in this journey. 💙"""
        
        return {
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'analysis': analysis_text,
            'mood_level': 5,  # Default neutral
            'language': language
        }
    
    def get_remedies_for_image_mood(self, mood_level: int, language: str) -> str:
        """Get specific remedies based on mood level detected from image."""
        from quick_remedies import QuickRemedies
        
        quick_remedies = QuickRemedies()
        return quick_remedies.get_remedies_by_emotion_level(mood_level, language)
    
    def render_image_analysis_interface(self, language: str):
        """Render the complete image analysis interface."""
        
        # Header
        if language == 'hi':
            st.markdown("""
            <div style="text-align: center; margin-bottom: 2rem;">
                <h1 style="color: #9D4EDD; font-size: 2.5rem;">📸 तस्वीर विश्लेषण</h1>
                <p style="color: #CCCCCC; font-size: 1.1rem;">अपनी तस्वीर अपलोड करें और AI से भावनात्मक स्थिति का विश्लेषण पाएं</p>
            </div>
            """, unsafe_allow_html=True)
            
            upload_text = "तस्वीर अपलोड करें"
            analyze_button_text = "विश्लेषण करें"
            no_image_text = "कृपया पहले कोई तस्वीर अपलोड करें"
            
        else:
            st.markdown("""
            <div style="text-align: center; margin-bottom: 2rem;">
                <h1 style="color: #9D4EDD; font-size: 2.5rem;">📸 Image Analysis</h1>
                <p style="color: #CCCCCC; font-size: 1.1rem;">Upload your photo to get AI-powered emotional insights</p>
            </div>
            """, unsafe_allow_html=True)
            
            upload_text = "Upload Image"
            analyze_button_text = "Analyze Image"
            no_image_text = "Please upload an image first"
        
        # Image upload section
        uploaded_file = st.file_uploader(
            upload_text,
            type=['png', 'jpg', 'jpeg'],
            help="Upload a clear photo of yourself for emotional analysis"
        )
        
        if uploaded_file is not None:
            # Display uploaded image
            image = Image.open(uploaded_file)
            
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                st.image(image, caption="Uploaded Image", use_column_width=True)
            
            # Analysis button
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                if st.button(analyze_button_text, type="primary", use_container_width=True):
                    with st.spinner("Analyzing your image..." if language == 'en' else "आपकी तस्वीर का विश्लेषण हो रहा है..."):
                        # Perform analysis
                        analysis_result = self.analyze_image_emotion(image, language)
                        
                        # Display results
                        self._display_analysis_results(analysis_result, language)
                        
                        # Show personalized remedies
                        remedies = self.get_remedies_for_image_mood(analysis_result['mood_level'], language)
                        if remedies:
                            st.markdown("---")
                            if language == 'hi':
                                st.markdown("### 🎯 आपके लिए व्यक्तिगत सुझाव")
                            else:
                                st.markdown("### 🎯 Personalized Suggestions for You")
                            st.markdown(remedies)
        else:
            st.info(no_image_text)
        
        # Show analysis history
        if st.session_state.image_analysis_history:
            st.markdown("---")
            if language == 'hi':
                st.markdown("### 📊 पिछले विश्लेषण")
            else:
                st.markdown("### 📊 Previous Analysis History")
            
            # Show only last 3 analyses to keep interface clean
            recent_analyses = st.session_state.image_analysis_history[-3:]
            
            for i, analysis in enumerate(reversed(recent_analyses)):
                with st.expander(f"Analysis {len(recent_analyses)-i} - {analysis['timestamp']}", expanded=False):
                    st.markdown(f"**Mood Level:** {analysis['mood_level']}/10")
                    st.markdown(f"**Analysis:**\n{analysis['analysis']}")
    
    def _display_analysis_results(self, analysis_result: Dict, language: str):
        """Display the analysis results in a formatted way."""
        mood_level = analysis_result['mood_level']
        analysis_text = analysis_result['analysis']
        
        # Determine color and emoji based on mood level
        if mood_level <= 2:
            color = "#FF4444"
            emoji = "😢"
            mood_desc = "Very Low" if language == 'en' else "बहुत कम"
        elif mood_level <= 4:
            color = "#FFA500" 
            emoji = "😕"
            mood_desc = "Low" if language == 'en' else "कम"
        elif mood_level <= 6:
            color = "#FFEA00"
            emoji = "😐"
            mood_desc = "Neutral" if language == 'en' else "सामान्य"
        elif mood_level <= 8:
            color = "#90EE90"
            emoji = "🙂"
            mood_desc = "Good" if language == 'en' else "अच्छा"
        else:
            color = "#39FF14"
            emoji = "😊"
            mood_desc = "Very Good" if language == 'en' else "बहुत अच्छा"
        
        # Display mood level
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, rgba(157, 78, 221, 0.1), rgba(58, 134, 255, 0.1)); 
             border: 2px solid {color}; border-radius: 15px; padding: 1.5rem; margin: 1rem 0; text-align: center;">
            <div style="font-size: 4rem; margin-bottom: 1rem;">{emoji}</div>
            <h2 style="color: {color}; margin-bottom: 0.5rem;">Detected Mood: {mood_level}/10 - {mood_desc}</h2>
            <p style="color: #CCCCCC;">AI analysis of your emotional state from the image</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Display detailed analysis
        st.markdown(f"""
        <div style="background: rgba(26, 26, 26, 0.8); border: 1px solid {color}; 
             border-radius: 10px; padding: 1.5rem; margin: 1rem 0;">
            <h3 style="color: {color}; margin-bottom: 1rem;">📝 Detailed Analysis</h3>
            <div style="color: #FFFFFF; line-height: 1.6; white-space: pre-wrap;">{analysis_text}</div>
        </div>
        """, unsafe_allow_html=True)
    
    def clear_history(self):
        """Clear the image analysis history."""
        st.session_state.image_analysis_history = []
    
    def export_history(self) -> str:
        """Export image analysis history as JSON string."""
        import json
        return json.dumps(st.session_state.image_analysis_history, indent=2)