# Blockchain-Based University Certificate Verification System

## Features
- University admin issues certificates.
- A SHA-256 fingerprint is registered in a Solidity smart contract.
- Student downloads a JSON certificate record.
- Employer uploads the JSON file to verify it against the blockchain.
- University admin can revoke a certificate.
- The contract stores a fingerprint and metadata, not personal student details.

## Requirements
- Windows 10/11, macOS, or Linux
- Python 3.10 or newer
- Internet access for the first run so `py-solc-x` can download Solidity compiler 0.8.20

## Run on Windows (PowerShell)

```powershell
cd blockchain_certificate_project
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

If PowerShell blocks activation, run this once in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

Open the local address printed by Streamlit, usually `http://localhost:8501`.

## Demonstration
1. Open **Issue Certificate (University)**.
2. Use synthetic values such as:
   - Certificate ID: `UMT-AI-2026-001`
   - Student name: `Ayesha Ahmed`
   - Student ID: `DEMO-001`
   - Degree: `BS Artificial Intelligence`
3. Click **Generate and issue certificate**.
4. Download the generated JSON file.
5. Open **Verify Certificate (Employer)** and upload the JSON. It should show VERIFIED.
6. To demonstrate tampering, edit the JSON's `student_name` or `degree_program`, save it, and upload it again. It should show INVALID.
7. To demonstrate revocation, use the **Revoke Certificate (University)** tab, enter the certificate ID, and revoke it. Upload the original JSON again; it should show REVOKED.

## Important prototype limitations
- The local Ethereum test chain is temporary and in-memory. Its data resets when the Streamlit process/session is restarted.
- This is a controlled academic demo, not a production university service.
- The UI uses the first local test-chain account as the university admin. In production, use secure admin authentication and wallet-signed transactions; never keep a university private key in a public web server.
- The certificate JSON is a simple demonstration credential, not a digitally signed official degree.
- Use synthetic data only. Do not upload real student records.
- A production deployment would need governance between universities/employers, secure identity and key management, privacy/legal review, backup, monitoring, and a persistent permissioned or consortium network.

## Project files
- `app.py` — Streamlit application, local chain setup, certificate hashing and verification
- `CertificateRegistry.sol` — Solidity smart contract
- `requirements.txt` — Python dependencies
