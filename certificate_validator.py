#!/usr/bin/env python3
"""
Basic Certificate Validation - File Signature Verification
Verifies a file signed with a private key using the corresponding public key.
"""

import argparse
import sys
from pathlib import Path
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa, dsa, ec
from cryptography.hazmat.backends import default_backend
from cryptography.exceptions import InvalidSignature


class CertificateValidator:
    """Validates file signatures using public key cryptography."""
    
    def __init__(self, public_key_path):
        """
        Initialize the validator with a public key.
        
        Args:
            public_key_path: Path to the public key file (PEM format)
        """
        self.public_key = self._load_public_key(public_key_path)
    
    def _load_public_key(self, key_path):
        """
        Load a public key from a PEM file.
        
        Args:
            key_path: Path to the public key file
            
        Returns:
            Public key object
        """
        try:
            with open(key_path, 'rb') as key_file:
                key_data = key_file.read()
            
            # Try to load as RSA public key
            try:
                return serialization.load_pem_public_key(key_data, backend=default_backend())
            except ValueError:
                pass
            
            # Try to load as SSH public key format
            try:
                return serialization.load_ssh_public_key(key_data, backend=default_backend())
            except ValueError:
                pass
            
            raise ValueError(f"Could not load public key from {key_path}. Unsupported format.")
            
        except FileNotFoundError:
            raise FileNotFoundError(f"Public key file not found: {key_path}")
        except Exception as e:
            raise ValueError(f"Error loading public key: {str(e)}")
    
    def verify_signature(self, file_path, signature_path):
        """
        Verify a file's signature using the public key.
        
        Args:
            file_path: Path to the file that was signed
            signature_path: Path to the signature file
            
        Returns:
            bool: True if signature is valid, False otherwise
        """
        try:
            # Read the file content
            with open(file_path, 'rb') as f:
                file_data = f.read()
            
            # Read the signature
            with open(signature_path, 'rb') as f:
                signature = f.read()
            
            # Determine the key type and verify
            if isinstance(self.public_key, rsa.RSAPublicKey):
                self.public_key.verify(
                    signature,
                    file_data,
                    padding.PSS(
                        mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=padding.PSS.MAX_LENGTH
                    ),
                    hashes.SHA256()
                )
            elif isinstance(self.public_key, ec.EllipticCurvePublicKey):
                self.public_key.verify(
                    signature,
                    file_data,
                    ec.ECDSA(hashes.SHA256())
                )
            elif isinstance(self.public_key, dsa.DSAPublicKey):
                self.public_key.verify(
                    signature,
                    file_data,
                    hashes.SHA256()
                )
            else:
                raise ValueError(f"Unsupported key type: {type(self.public_key)}")
            
            return True
            
        except InvalidSignature:
            return False
        except FileNotFoundError as e:
            raise FileNotFoundError(f"File not found: {str(e)}")
        except Exception as e:
            raise ValueError(f"Error during verification: {str(e)}")
    
    def verify_signature_base64(self, file_path, signature_path):
        """
        Verify a file's signature when the signature is stored in base64 format.
        
        Args:
            file_path: Path to the file that was signed
            signature_path: Path to the base64-encoded signature file
            
        Returns:
            bool: True if signature is valid, False otherwise
        """
        import base64
        
        try:
            # Read the file content
            with open(file_path, 'rb') as f:
                file_data = f.read()
            
            # Read and decode the base64 signature
            with open(signature_path, 'r') as f:
                signature_b64 = f.read().strip()
            
            signature = base64.b64decode(signature_b64)
            
            # Verify using the decoded signature
            return self._verify_with_signature(file_data, signature)
            
        except FileNotFoundError as e:
            raise FileNotFoundError(f"File not found: {str(e)}")
        except Exception as e:
            raise ValueError(f"Error during base64 signature verification: {str(e)}")
    
    def _verify_with_signature(self, file_data, signature):
        """Internal method to verify signature with raw data."""
        try:
            if isinstance(self.public_key, rsa.RSAPublicKey):
                self.public_key.verify(
                    signature,
                    file_data,
                    padding.PSS(
                        mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=padding.PSS.MAX_LENGTH
                    ),
                    hashes.SHA256()
                )
            elif isinstance(self.public_key, ec.EllipticCurvePublicKey):
                self.public_key.verify(
                    signature,
                    file_data,
                    ec.ECDSA(hashes.SHA256())
                )
            elif isinstance(self.public_key, dsa.DSAPublicKey):
                self.public_key.verify(
                    signature,
                    file_data,
                    hashes.SHA256()
                )
            else:
                raise ValueError(f"Unsupported key type: {type(self.public_key)}")
            
            return True
            
        except InvalidSignature:
            return False


def main():
    """Main entry point for the certificate validator."""
    parser = argparse.ArgumentParser(
        description='Verify a file signature using a public key',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Verify a file with binary signature
  python certificate_validator.py -k public_key.pem -f document.txt -s signature.bin
  
  # Verify a file with base64 signature
  python certificate_validator.py -k public_key.pem -f document.txt -s signature.b64 --base64
        """
    )
    
    parser.add_argument(
        '-k', '--public-key',
        required=True,
        help='Path to the public key file (PEM format)'
    )
    
    parser.add_argument(
        '-f', '--file',
        required=True,
        help='Path to the file to verify'
    )
    
    parser.add_argument(
        '-s', '--signature',
        required=True,
        help='Path to the signature file'
    )
    
    parser.add_argument(
        '--base64',
        action='store_true',
        help='Signature file is base64 encoded'
    )
    
    args = parser.parse_args()
    
    # Validate file paths
    if not Path(args.public_key).exists():
        print(f"Error: Public key file not found: {args.public_key}", file=sys.stderr)
        sys.exit(1)
    
    if not Path(args.file).exists():
        print(f"Error: File to verify not found: {args.file}", file=sys.stderr)
        sys.exit(1)
    
    if not Path(args.signature).exists():
        print(f"Error: Signature file not found: {args.signature}", file=sys.stderr)
        sys.exit(1)
    
    try:
        # Create validator and verify
        validator = CertificateValidator(args.public_key)
        
        if args.base64:
            # Handle base64 signature
            import base64
            with open(args.file, 'rb') as f:
                file_data = f.read()
            with open(args.signature, 'r') as f:
                signature_b64 = f.read().strip()
            signature = base64.b64decode(signature_b64)
            
            # Verify
            if isinstance(validator.public_key, rsa.RSAPublicKey):
                try:
                    validator.public_key.verify(
                        signature,
                        file_data,
                        padding.PSS(
                            mgf=padding.MGF1(hashes.SHA256()),
                            salt_length=padding.PSS.MAX_LENGTH
                        ),
                        hashes.SHA256()
                    )
                    print("✓ Signature is VALID")
                    sys.exit(0)
                except InvalidSignature:
                    print("✗ Signature is INVALID")
                    sys.exit(1)
            elif isinstance(validator.public_key, ec.EllipticCurvePublicKey):
                try:
                    validator.public_key.verify(
                        signature,
                        file_data,
                        ec.ECDSA(hashes.SHA256())
                    )
                    print("✓ Signature is VALID")
                    sys.exit(0)
                except InvalidSignature:
                    print("✗ Signature is INVALID")
                    sys.exit(1)
            else:
                print(f"Error: Unsupported key type: {type(validator.public_key)}", file=sys.stderr)
                sys.exit(1)
        else:
            # Binary signature
            is_valid = validator.verify_signature(args.file, args.signature)
            
            if is_valid:
                print("✓ Signature is VALID")
                sys.exit(0)
            else:
                print("✗ Signature is INVALID")
                sys.exit(1)
                
    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()

