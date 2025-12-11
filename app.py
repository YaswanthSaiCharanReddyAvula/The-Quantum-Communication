import streamlit as st
import sys
import os

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from qkd.bb84 import BB84Protocol
from qkd.ekert91 import E91Protocol
from qkd.visualization import QKDVisualizer
from qkd.security_analysis import QKDSecurityAnalyzer
from crypto.aes import AESCipher
from ui.layout import QKDInterface

def main():
    st.set_page_config(
        page_title="Advanced QKD Simulator",
        page_icon="🔐",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("🔐 Advanced Quantum Key Distribution Simulator")
    st.markdown("---")
    
    # Initialize all components
    bb84 = BB84Protocol()
    ekert91 = E91Protocol()
    visualizer = QKDVisualizer()
    security_analyzer = QKDSecurityAnalyzer()
    aes_cipher = AESCipher()
    ui = QKDInterface()
    
    # Main interface with enhanced protocols
    ui.render_main_interface(bb84, ekert91, visualizer, security_analyzer, aes_cipher)

if __name__ == "__main__":
    main()


