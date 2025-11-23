# Basic Certificate Validation

A Python project for verifying file signatures using public key cryptography. This tool allows you to verify that a file has been signed with a specific private key by using the corresponding public key.

## Features

- **Web Interface**: User-friendly Streamlit web application for easy signature verification
- Verify file signatures using RSA, ECDSA, or DSA public keys
- Support for PEM format public keys
- Support for both binary and base64-encoded signatures
- Command-line interface for easy integration
- Python API for programmatic use

## Installation

1. Install Python 3.7 or higher

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. (Optional) For web interface, Streamlit will be installed automatically with the requirements

## Usage

### Web Interface (Recommended)

Launch the user-friendly web interface:

**Windows:**
```bash
run_web_app.bat
```

**Linux/Mac:**
```bash
chmod +x run_web_app.sh
./run_web_app.sh
```

**Or directly with Python:**
```bash
python -m streamlit run app.py
```

**Note:** If `streamlit` command is not found, use `python -m streamlit` instead. This works regardless of PATH configuration.

This will open a web browser with an intuitive interface where you can:
- Upload your public key file
- Upload the file to verify
- Upload the signature file
- Select signature format (binary or base64)
- Click to verify and see results

The web interface will be available at `http://localhost:8501` by default.

### Command Line

Basic usage:
```bash
python certificate_validator.py -k public_key.pem -f document.txt -s signature.bin
```

With base64-encoded signature:
```bash
python certificate_validator.py -k public_key.pem -f document.txt -s signature.b64 --base64
```

### Arguments

- `-k, --public-key`: Path to the public key file (PEM format) - **Required**
- `-f, --file`: Path to the file to verify - **Required**
- `-s, --signature`: Path to the signature file - **Required**
- `--base64`: Flag to indicate the signature file is base64 encoded

### Python API

```python
from certificate_validator import CertificateValidator

# Initialize validator with public key
validator = CertificateValidator('public_key.pem')

# Verify signature
is_valid = validator.verify_signature('document.txt', 'signature.bin')

if is_valid:
    print("Signature is valid!")
else:
    print("Signature is invalid!")
```

## How It Works

1. **Public Key Loading**: The tool loads a public key from a PEM file
2. **File Reading**: Reads the original file that was signed
3. **Signature Reading**: Reads the signature file (binary or base64)
4. **Verification**: Uses cryptographic algorithms to verify that the signature matches the file content and was created with the corresponding private key

## Supported Key Types

- **RSA**: Uses PSS padding with SHA-256
- **ECDSA**: Uses SHA-256 hash
- **DSA**: Uses SHA-256 hash

## Example Workflow

### 1. Generate a Key Pair (using OpenSSL)

```bash
# Generate private key
openssl genrsa -out private_key.pem 2048

# Extract public key
openssl rsa -in private_key.pem -pubout -out public_key.pem
```

### 2. Sign a File (using OpenSSL)

```bash
# Sign a file (creates binary signature)
openssl dgst -sha256 -sign private_key.pem -out signature.bin document.txt

# Or create base64 signature
openssl dgst -sha256 -sign private_key.pem | base64 > signature.b64
```

### 3. Verify the Signature

```bash
# Verify with binary signature
python certificate_validator.py -k public_key.pem -f document.txt -s signature.bin

# Verify with base64 signature
python certificate_validator.py -k public_key.pem -f document.txt -s signature.b64 --base64
```

## Error Handling

The tool will exit with:
- **Exit code 0**: Signature is valid
- **Exit code 1**: Signature is invalid or an error occurred

## Troubleshooting

### "streamlit is not recognized" Error

If you get an error that `streamlit` command is not found, this is because the Streamlit executable is not in your PATH. Use this command instead:

```bash
python -m streamlit run app.py
```

This works regardless of PATH configuration and is the recommended way to run Streamlit.

### Adding Scripts Directory to PATH (Optional)

If you want to use `streamlit` directly, you can add the Scripts directory to your PATH:

**Windows:**
1. Find your Python Scripts directory (usually `C:\Users\YourUsername\AppData\Roaming\Python\Python310\Scripts`)
2. Add it to your system PATH environment variable
3. Restart your terminal

**Linux/Mac:**
Add to your `~/.bashrc` or `~/.zshrc`:
```bash
export PATH="$HOME/.local/bin:$PATH"
```

## Security Notes

- Never share your private key
- Always verify signatures before trusting file contents
- Use strong key sizes (2048+ bits for RSA)
- Keep your public keys in a secure location

## License

This project is provided as-is for educational and practical use.

