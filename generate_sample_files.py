#!/usr/bin/env python3
"""
Generate sample files for testing the certificate validator.
Creates a key pair, a sample document, and its signature.
"""

import os
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend
import base64


def generate_sample_files():
    """Generate all sample files needed for testing."""
    
    print("🔐 Generating sample files for certificate validation testing...")
    print()
    
    # Generate private key
    print("1. Generating RSA private key (2048 bits)...")
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )
    
    # Save private key (for reference, not needed for validation)
    private_key_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )
    
    with open("sample_private_key.pem", "wb") as f:
        f.write(private_key_pem)
    print("   ✓ Created: sample_private_key.pem")
    
    # Extract and save public key
    print("2. Extracting public key...")
    public_key = private_key.public_key()
    public_key_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )
    
    with open("sample_public_key.pem", "wb") as f:
        f.write(public_key_pem)
    print("   ✓ Created: sample_public_key.pem")
    
    # Create sample document
    print("3. Creating sample document...")
    sample_text = """Certificate Validation Test Document
========================================

This is a sample document for testing the certificate validation system.

Document Information:
- Created: 2025
- Purpose: Testing signature verification
- Content: Sample text for validation

This document demonstrates how digital signatures work. When this file
is signed with a private key, anyone with the corresponding public key
can verify that:
1. The file has not been tampered with
2. The file was signed by the holder of the private key
3. The signature is authentic

End of test document.
"""
    
    with open("sample_document.txt", "w", encoding="utf-8") as f:
        f.write(sample_text)
    print("   ✓ Created: sample_document.txt")
    
    # Read document for signing
    with open("sample_document.txt", "rb") as f:
        document_data = f.read()
    
    # Sign the document (binary signature)
    print("4. Signing document with private key...")
    signature = private_key.sign(
        document_data,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    
    # Save binary signature
    with open("sample_signature.bin", "wb") as f:
        f.write(signature)
    print("   ✓ Created: sample_signature.bin (binary format)")
    
    # Save base64 signature
    signature_b64 = base64.b64encode(signature).decode('utf-8')
    with open("sample_signature.b64", "w") as f:
        f.write(signature_b64)
    print("   ✓ Created: sample_signature.b64 (base64 format)")
    
    print()
    print("=" * 60)
    print("✅ Sample files generated successfully!")
    print("=" * 60)
    print()
    print("Files created:")
    print("  📄 sample_public_key.pem  - Public key (upload this)")
    print("  📄 sample_document.txt    - Document to verify (upload this)")
    print("  📄 sample_signature.bin   - Binary signature (upload this)")
    print("  📄 sample_signature.b64   - Base64 signature (alternative)")
    print()
    print("Note: sample_private_key.pem was also created for reference,")
    print("      but is NOT needed for verification.")
    print()
    print("To test the validator:")
    print("  1. Upload sample_public_key.pem as the public key")
    print("  2. Upload sample_document.txt as the file to verify")
    print("  3. Upload sample_signature.bin as the signature (select Binary format)")
    print("     OR upload sample_signature.b64 (select Base64 format)")
    print()


if __name__ == "__main__":
    try:
        generate_sample_files()
    except Exception as e:
        print(f"❌ Error generating sample files: {str(e)}")
        import traceback
        traceback.print_exc()

