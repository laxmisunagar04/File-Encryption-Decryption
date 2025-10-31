import streamlit as st
import os
import time
import pandas as pd
import plotly.express as px
from simple_crypto_utils import SimpleEncryptionManager as EncryptionManager
import base64

class FileEncryptionApp:
    def __init__(self):
        self.crypto_manager = EncryptionManager()
        self.setup_page()
    
    def setup_page(self):
        """Configure the Streamlit page"""
        st.set_page_config(
            page_title="File Encryption & Decryption",
            page_icon="🔒",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        st.title("🔒 File Encryption & Decryption App")
        st.markdown("""
        Secure your files with military-grade encryption algorithms.
        Upload any file (text, image, PDF, etc.) and encrypt it with your chosen algorithm.
        """)
    
    def get_file_size_mb(self, size_bytes):
        """Convert bytes to MB"""
        return round(size_bytes / (1024 * 1024), 2)
    
    def display_stats(self, stats, operation):
        """Display encryption/decryption statistics"""
        st.subheader(f"📊 {operation.capitalize()} Statistics")
        
        col1, col2, col3 = st.columns(3)
        
        if operation == "encryption":
            with col1:
                st.metric(
                    label="Original Size",
                    value=f"{self.get_file_size_mb(stats['original_size'])} MB"
                )
            with col2:
                st.metric(
                    label="Encrypted Size",
                    value=f"{self.get_file_size_mb(stats['encrypted_size'])} MB"
                )
            with col3:
                st.metric(
                    label="Size Change",
                    value=f"{((stats['encrypted_size'] - stats['original_size']) / stats['original_size'] * 100):.1f}%"
                )
        
        col4, col5 = st.columns(2)
        with col4:
            st.metric(
                label=f"{operation.capitalize()} Time",
                value=f"{stats[f'{operation}_time']:.3f}s"
            )
        with col5:
            st.metric(
                label="Algorithm",
                value=stats['algorithm']
            )
    
    def get_download_link(self, data, filename, text):
        """Generate a download link for the file"""
        b64 = base64.b64encode(data).decode()
        href = f'<a href="data:application/octet-stream;base64,{b64}" download="{filename}">{text}</a>'
        return href
    
    def run(self):
        """Main application logic"""
        # Sidebar for navigation
        st.sidebar.title("Navigation")
        operation = st.sidebar.radio(
            "Choose Operation:",
            ["Encrypt File", "Decrypt File"]
        )
        
        # Main content area
        if operation == "Encrypt File":
            self.encrypt_interface()
        else:
            self.decrypt_interface()
        
        # Information section
        with st.expander("ℹ️ About Encryption Algorithms"):
            st.markdown("""
            **AES (Advanced Encryption Standard)**
            - 256-bit key size
            - Considered highly secure
            - Used by governments worldwide
            
            **DES (Data Encryption Standard)**
            - 56-bit key size
            - Legacy algorithm, less secure
            - Good for learning purposes
            
            **Blowfish**
            - Variable key length (32-448 bits)
            - Fast and secure
            - Good for general purpose encryption
            """)
    
    def encrypt_interface(self):
        """Interface for file encryption"""
        st.header("🔐 Encrypt File")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # File upload
            uploaded_file = st.file_uploader(
                "Choose a file to encrypt",
                type=None,  # All file types
                help="Upload any file type (text, image, PDF, etc.)"
            )
        
        with col2:
            # Algorithm selection
            algorithm = st.selectbox(
                "Encryption Algorithm",
                options=list(self.crypto_manager.supported_algorithms),
                help="Choose the encryption algorithm"
            )
            
            # Password input
            password = st.text_input(
                "Encryption Password",
                type="password",
                help="Enter a strong password for encryption"
            )
            
            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                help="Re-enter the same password"
            )
        
        if uploaded_file is not None:
            # Display file info
            st.subheader("📄 File Information")
            file_details = {
                "Filename": uploaded_file.name,
                "File size": f"{self.get_file_size_mb(uploaded_file.size)} MB",
                "File type": uploaded_file.type
            }
            st.json(file_details)
            
            if st.button("🚀 Start Encryption", type="primary"):
                if not password:
                    st.error("⚠️ Please enter a password")
                    return
                
                if password != confirm_password:
                    st.error("⚠️ Passwords do not match")
                    return
                
                # Encryption process with progress
                with st.spinner(f"Encrypting {uploaded_file.name} with {algorithm}..."):
                    progress_bar = st.progress(0)
                    
                    # Simulate progress steps
                    for i in range(100):
                        time.sleep(0.01)
                        progress_bar.progress(i + 1)
                    
                    # Perform encryption
                    try:
                        # Save uploaded file temporarily
                        with open("temp_file", "wb") as f:
                            f.write(uploaded_file.getbuffer())
                        
                        # Encrypt file
                        encrypted_data, stats = self.crypto_manager.encrypt_file(
                            "temp_file", algorithm, password
                        )
                        
                        # Clean up temp file
                        if os.path.exists("temp_file"):
                            os.remove("temp_file")
                        
                        progress_bar.empty()
                        
                        # Display success and stats
                        st.success("✅ Encryption completed successfully!")
                        
                        # Show statistics
                        self.display_stats(stats, "encryption")
                        
                        # Download link
                        encrypted_filename = f"encrypted_{uploaded_file.name}.enc"
                        st.markdown(
                            self.get_download_link(
                                encrypted_data,
                                encrypted_filename,
                                "📥 Download Encrypted File"
                            ),
                            unsafe_allow_html=True
                        )
                        
                    except Exception as e:
                        st.error(f"❌ Encryption failed: {str(e)}")
    
    def decrypt_interface(self):
        """Interface for file decryption"""
        st.header("🔓 Decrypt File")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # File upload for decryption
            encrypted_file = st.file_uploader(
                "Choose encrypted file to decrypt",
                type=['enc'],
                help="Upload a file that was encrypted with this app"
            )
        
        with col2:
            # Algorithm selection
            algorithm = st.selectbox(
                "Decryption Algorithm",
                options=list(self.crypto_manager.supported_algorithms),
                help="Select the same algorithm used for encryption"
            )
            
            # Password input
            password = st.text_input(
                "Decryption Password",
                type="password",
                help="Enter the password used for encryption"
            )
        
        if encrypted_file is not None:
            if st.button("🚀 Start Decryption", type="primary"):
                if not password:
                    st.error("⚠️ Please enter the decryption password")
                    return
                
                # Decryption process with progress
                with st.spinner(f"Decrypting {encrypted_file.name}..."):
                    progress_bar = st.progress(0)
                    
                    # Simulate progress steps
                    for i in range(100):
                        time.sleep(0.01)
                        progress_bar.progress(i + 1)
                    
                    # Perform decryption
                    try:
                        # Save uploaded file temporarily
                        with open("temp_encrypted", "wb") as f:
                            f.write(encrypted_file.getbuffer())
                        
                        # Decrypt file
                        decrypted_data, stats = self.crypto_manager.decrypt_file(
                            "temp_encrypted", algorithm, password
                        )
                        
                        # Clean up temp file
                        if os.path.exists("temp_encrypted"):
                            os.remove("temp_encrypted")
                        
                        progress_bar.empty()
                        
                        # Display success and stats
                        st.success("✅ Decryption completed successfully!")
                        
                        # Show statistics
                        self.display_stats(stats, "decryption")
                        
                        # Determine original filename
                        original_filename = encrypted_file.name.replace('encrypted_', '').replace('.enc', '')
                        
                        # Download link
                        st.markdown(
                            self.get_download_link(
                                decrypted_data,
                                original_filename,
                                "📥 Download Decrypted File"
                            ),
                            unsafe_allow_html=True
                        )
                        
                    except Exception as e:
                        st.error(f"❌ Decryption failed: {str(e)}")
                        st.info("💡 Make sure you're using the correct algorithm and password")

def main():
    app = FileEncryptionApp()
    app.run()

if __name__ == "__main__":
    main()