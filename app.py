#!/usr/bin/env python3
"""
Streamlit Web Interface for Certificate Validation
User-friendly web interface for verifying file signatures.
"""

import streamlit as st
import tempfile
import os
from pathlib import Path
from certificate_validator import CertificateValidator
import base64


# Page configuration
st.set_page_config(
    page_title="Certificate Validator",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 2px solid #28a745;
        color: #155724;
        margin: 1rem 0;
    }
    .error-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #f8d7da;
        border: 2px solid #dc3545;
        color: #721c24;
        margin: 1rem 0;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d1ecf1;
        border: 2px solid #17a2b8;
        color: #0c5460;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">🔐 Certificate Validator</div>', unsafe_allow_html=True)
st.markdown("---")

# Sidebar with instructions
with st.sidebar:
    st.header("📖 Instructions")
    st.markdown("""
    **How to use:**
    1. Upload your public key file (PEM format)
    2. Upload the file you want to verify
    3. Upload the signature file
    4. Select signature format (binary or base64)
    5. Click "Verify Signature"
    
    **Supported formats:**
    - Public keys: PEM format (RSA, ECDSA, DSA)
    - Signatures: Binary (.bin) or Base64 (.b64, .txt)
    - Files: Any file type
    """)
    
    st.markdown("---")
    st.header("ℹ️ About")
    st.markdown("""
    This tool verifies that a file was signed with a specific private key by using the corresponding public key.
    
    **Security Features:**
    - Supports RSA, ECDSA, and DSA algorithms
    - SHA-256 hashing
    - Secure signature verification
    """)

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.header("📤 Upload Files")
    
    # File uploaders
    public_key_file = st.file_uploader(
        "Upload Public Key (PEM format)",
        type=['pem', 'key', 'pub'],
        help="Upload the public key file in PEM format"
    )
    
    file_to_verify = st.file_uploader(
        "Upload File to Verify",
        help="Upload the file that was signed"
    )
    
    signature_file = st.file_uploader(
        "Upload Signature File",
        type=['bin', 'b64', 'txt', 'sig'],
        help="Upload the signature file (binary or base64)"
    )
    
    # Signature format selection
    signature_format = st.radio(
        "Signature Format",
        ["Binary", "Base64"],
        help="Select whether your signature is in binary or base64 format"
    )
    
    st.markdown("---")
    
    # Verify button
    verify_button = st.button(
        "🔍 Verify Signature",
        type="primary",
        use_container_width=True
    )

with col2:
    st.header("📋 Status")
    
    if verify_button:
        # Validate inputs
        if not public_key_file:
            st.error("❌ Please upload a public key file")
        elif not file_to_verify:
            st.error("❌ Please upload a file to verify")
        elif not signature_file:
            st.error("❌ Please upload a signature file")
        else:
            # Create temporary files
            with tempfile.TemporaryDirectory() as temp_dir:
                try:
                    # Save uploaded files to temporary directory
                    public_key_path = os.path.join(temp_dir, "public_key.pem")
                    file_path = os.path.join(temp_dir, "file_to_verify")
                    signature_path = os.path.join(temp_dir, "signature")
                    
                    with open(public_key_path, 'wb') as f:
                        f.write(public_key_file.getvalue())
                    
                    with open(file_path, 'wb') as f:
                        f.write(file_to_verify.getvalue())
                    
                    # Handle signature based on format
                    if signature_format == "Base64":
                        signature_data = signature_file.read()
                        if isinstance(signature_data, bytes):
                            try:
                                signature_data = signature_data.decode('utf-8').strip()
                            except:
                                pass
                        signature_b64 = signature_data if isinstance(signature_data, str) else signature_data.decode('utf-8')
                        signature = base64.b64decode(signature_b64)
                        with open(signature_path, 'wb') as f:
                            f.write(signature)
                        use_base64 = True
                    else:
                        with open(signature_path, 'wb') as f:
                            f.write(signature_file.getvalue())
                        use_base64 = False
                    
                    # Initialize validator and verify
                    with st.spinner("🔍 Verifying signature..."):
                        validator = CertificateValidator(public_key_path)
                        
                        # Use the validator's verify_signature method
                        is_valid = validator.verify_signature(file_path, signature_path)
                        
                        # Display result
                        if is_valid:
                            st.markdown("""
                            <div class="success-box">
                                <h2>✅ Signature is VALID</h2>
                                <p>The file signature has been successfully verified. The file is authentic and has not been tampered with.</p>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            st.balloons()
                        else:
                            st.markdown("""
                            <div class="error-box">
                                <h2>❌ Signature is INVALID</h2>
                                <p>The signature verification failed. This could mean:</p>
                                <ul>
                                    <li>The file has been modified since signing</li>
                                    <li>The signature file is incorrect</li>
                                    <li>The public key doesn't match the private key used for signing</li>
                                </ul>
                            </div>
                            """, unsafe_allow_html=True)
                            
                except Exception as e:
                    st.markdown(f"""
                    <div class="error-box">
                        <h2>❌ Error</h2>
                        <p>{str(e)}</p>
                    </div>
                    """, unsafe_allow_html=True)
    else:
        st.info("👆 Upload files and click 'Verify Signature' to begin")

# Additional information section
st.markdown("---")
st.header("📚 Additional Information")

tab1, tab2, tab3 = st.tabs(["How It Works", "Command Line Usage", "Examples"])

with tab1:
    st.markdown("""
    ### How Signature Verification Works
    
    1. **Public Key Loading**: The tool loads a public key from the uploaded PEM file
    2. **File Reading**: Reads the original file that was signed
    3. **Signature Reading**: Reads and decodes the signature file (binary or base64)
    4. **Verification**: Uses cryptographic algorithms to verify that:
       - The signature matches the file content
       - The signature was created with the corresponding private key
       - The file has not been tampered with
    
    ### Supported Algorithms
    - **RSA**: Uses PSS padding with SHA-256
    - **ECDSA**: Uses SHA-256 hash
    - **DSA**: Uses SHA-256 hash
    """)

with tab2:
    st.markdown("""
    ### Command Line Interface
    
    You can also use the command-line tool:
    
    ```bash
    # Verify binary signature
    python certificate_validator.py -k public_key.pem -f document.txt -s signature.bin
    
    # Verify base64 signature
    python certificate_validator.py -k public_key.pem -f document.txt -s signature.b64 --base64
    ```
    
    For more information, see the README.md file.
    """)

with tab3:
    st.markdown("""
    ### Example: Generate Keys and Sign a File
    
    **1. Generate a key pair using OpenSSL:**
    ```bash
    openssl genrsa -out private_key.pem 2048
    openssl rsa -in private_key.pem -pubout -out public_key.pem
    ```
    
    **2. Sign a file:**
    ```bash
    openssl dgst -sha256 -sign private_key.pem -out signature.bin document.txt
    ```
    
    **3. Verify using this tool:**
    - Upload `public_key.pem` as the public key
    - Upload `document.txt` as the file to verify
    - Upload `signature.bin` as the signature
    - Select "Binary" format
    - Click "Verify Signature"
    """)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666; padding: 1rem;'>"
    "Certificate Validator - Secure File Signature Verification"
    "</div>",
    unsafe_allow_html=True
)

