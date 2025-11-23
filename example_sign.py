#!/usr/bin/env python3
"""
Example script to generate a signature for a file.
This demonstrates how to create signatures that can be verified with certificate_validator.py
"""

import argparse
import base64
import sys
from pathlib import Path
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.backends import default_backend


def sign_file(private_key_path, file_path, signature_path, use_base64=False):
    """
    Sign a file using a private key.
    
    Args:
        private_key_path: Path to the private key file (PEM format)
        file_path: Path to the file to sign
        signature_path: Path where the signature will be saved
        use_base64: If True, save signature as base64 encoded
    """
    try:
        # Load private key
        with open(private_key_path, 'rb') as key_file:
            private_key = serialization.load_pem_private_key(
                key_file.read(),
                password=None,  # Add password=b'your_password' if key is encrypted
                backend=default_backend()
            )
        
        # Read file to sign
        with open(file_path, 'rb') as f:
            file_data = f.read()
        
        # Sign the file
        if isinstance(private_key, rsa.RSAPrivateKey):
            signature = private_key.sign(
                file_data,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
        else:
            raise ValueError(f"Unsupported key type: {type(private_key)}")
        
        # Save signature
        if use_base64:
            signature_b64 = base64.b64encode(signature).decode('utf-8')
            with open(signature_path, 'w') as f:
                f.write(signature_b64)
            print(f"Base64 signature saved to: {signature_path}")
        else:
            with open(signature_path, 'wb') as f:
                f.write(signature)
            print(f"Binary signature saved to: {signature_path}")
        
        print("File signed successfully!")
        
    except FileNotFoundError as e:
        print(f"Error: File not found: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)


def main():
    """Main entry point for the signing script."""
    parser = argparse.ArgumentParser(
        description='Sign a file using a private key',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Create binary signature
  python example_sign.py -k private_key.pem -f document.txt -s signature.bin
  
  # Create base64 signature
  python example_sign.py -k private_key.pem -f document.txt -s signature.b64 --base64
        """
    )
    
    parser.add_argument(
        '-k', '--private-key',
        required=True,
        help='Path to the private key file (PEM format)'
    )
    
    parser.add_argument(
        '-f', '--file',
        required=True,
        help='Path to the file to sign'
    )
    
    parser.add_argument(
        '-s', '--signature',
        required=True,
        help='Path where the signature will be saved'
    )
    
    parser.add_argument(
        '--base64',
        action='store_true',
        help='Save signature as base64 encoded'
    )
    
    args = parser.parse_args()
    
    # Validate file paths
    if not Path(args.private_key).exists():
        print(f"Error: Private key file not found: {args.private_key}", file=sys.stderr)
        sys.exit(1)
    
    if not Path(args.file).exists():
        print(f"Error: File to sign not found: {args.file}", file=sys.stderr)
        sys.exit(1)
    
    sign_file(args.private_key, args.file, args.signature, args.base64)


if __name__ == '__main__':
    main()

