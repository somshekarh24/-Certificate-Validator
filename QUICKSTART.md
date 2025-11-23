# Quick Start Guide

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Generate a Key Pair

Using OpenSSL (recommended):

```bash
# Generate a 2048-bit RSA private key
openssl genrsa -out private_key.pem 2048

# Extract the public key
openssl rsa -in private_key.pem -pubout -out public_key.pem
```

Or using Python (requires cryptography library):

```python
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend

# Generate private key
private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048,
    backend=default_backend()
)

# Save private key
with open("private_key.pem", "wb") as f:
    f.write(private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    ))

# Save public key
public_key = private_key.public_key()
with open("public_key.pem", "wb") as f:
    f.write(public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ))
```

## Step 3: Create a Test File

```bash
echo "This is a test document for signature verification." > test_document.txt
```

## Step 4: Sign the File

Using OpenSSL:

```bash
# Binary signature
openssl dgst -sha256 -sign private_key.pem -out signature.bin test_document.txt

# Base64 signature (alternative)
openssl dgst -sha256 -sign private_key.pem | base64 > signature.b64
```

Or using the provided Python script:

```bash
# Binary signature
python example_sign.py -k private_key.pem -f test_document.txt -s signature.bin

# Base64 signature
python example_sign.py -k private_key.pem -f test_document.txt -s signature.b64 --base64
```

## Step 5: Verify the Signature

```bash
# Verify binary signature
python certificate_validator.py -k public_key.pem -f test_document.txt -s signature.bin

# Verify base64 signature
python certificate_validator.py -k public_key.pem -f test_document.txt -s signature.b64 --base64
```

## Expected Output

If the signature is valid:
```
✓ Signature is VALID
```

If the signature is invalid:
```
✗ Signature is INVALID
```

## Testing Invalid Signatures

To test that the validator correctly rejects invalid signatures:

1. Modify the file after signing:
```bash
echo "Modified content" >> test_document.txt
python certificate_validator.py -k public_key.pem -f test_document.txt -s signature.bin
# Should output: ✗ Signature is INVALID
```

2. Use the wrong public key:
```bash
# Generate another key pair
openssl genrsa -out wrong_private_key.pem 2048
openssl rsa -in wrong_private_key.pem -pubout -out wrong_public_key.pem

# Try to verify with wrong key
python certificate_validator.py -k wrong_public_key.pem -f test_document.txt -s signature.bin
# Should output: ✗ Signature is INVALID
```

## Troubleshooting

### "Could not load public key"
- Ensure the public key is in PEM format
- Check that the file path is correct
- Verify the key file is not corrupted

### "Signature is INVALID" (but you expect it to be valid)
- Ensure you're using the public key that corresponds to the private key used for signing
- Check that the file hasn't been modified since signing
- Verify the signature file is correct and not corrupted
- Make sure you're using the correct signature format flag (--base64 if needed)

### "File not found"
- Check all file paths are correct
- Use absolute paths if relative paths don't work
- Ensure files exist in the specified locations

