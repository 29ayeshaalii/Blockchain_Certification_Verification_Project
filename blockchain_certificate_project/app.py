import json
import hashlib
import secrets
from datetime import date, datetime, timezone

import streamlit as st
from web3 import Web3, EthereumTesterProvider
from solcx import compile_source, install_solc, set_solc_version

CONTRACT_SOURCE = open("CertificateRegistry.sol", "r", encoding="utf-8").read()
SOLC_VERSION = "0.8.20"

st.set_page_config(page_title="Blockchain Certificate Verification", page_icon="🎓", layout="wide")


def canonical_hash(payload: dict) -> str:
    """Create a deterministic SHA-256 fingerprint of the certificate JSON."""
    raw = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


@st.cache_resource
def create_blockchain():
    # EthereumTesterProvider creates a local, in-memory Ethereum-compatible chain.
    w3 = Web3(EthereumTesterProvider())
    w3.eth.default_account = w3.eth.accounts[0]

    try:
        set_solc_version(SOLC_VERSION)
    except Exception:
        install_solc(SOLC_VERSION)
        set_solc_version(SOLC_VERSION)

    compiled = compile_source(
        CONTRACT_SOURCE,
        output_values=["abi", "bin"],
        solc_version=SOLC_VERSION,
    )
    _, contract_interface = compiled.popitem()
    abi = contract_interface["abi"]
    bytecode = contract_interface["bin"]

    factory = w3.eth.contract(abi=abi, bytecode=bytecode)
    tx_hash = factory.constructor().transact()
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    contract = w3.eth.contract(address=receipt.contractAddress, abi=abi)

    return w3, contract, w3.eth.accounts[0], receipt.contractAddress


def get_chain():
    if "chain_bundle" not in st.session_state:
        with st.spinner("Starting local blockchain and deploying smart contract..."):
            st.session_state.chain_bundle = create_blockchain()
    return st.session_state.chain_bundle


def make_certificate_payload(cert_id, student_name, student_id, degree, issue_date):
    # Random salt makes guessing the hash from common personal details harder.
    return {
        "certificate_id": cert_id.strip(),
        "student_name": student_name.strip(),
        "student_id": student_id.strip(),
        "degree_program": degree.strip(),
        "issue_date": issue_date.isoformat(),
        "salt": secrets.token_hex(16),
    }


st.title("🎓 Blockchain-Based University Certificate Verification")
st.caption("Academic demonstration prototype | Synthetic data only")

st.warning(
    "This is a semester-project prototype using a temporary local blockchain. "
    "Its chain resets when the app session/server is restarted. Do not enter real student data."
)

try:
    w3, contract, admin_address, contract_address = get_chain()
except Exception as exc:
    st.error("Could not start the local blockchain or compile the smart contract.")
    st.exception(exc)
    st.info(
        "Check that the requirements are installed and that the machine has internet "
        "access the first time, so py-solc-x can download Solidity compiler 0.8.20."
    )
    st.stop()

with st.sidebar:
    st.header("Network information")
    st.success("Local Ethereum-compatible chain running")
    st.write("**Admin account**")
    st.code(admin_address)
    st.write("**Smart contract address**")
    st.code(contract_address)
    st.write("**Chain ID**")
    st.write(w3.eth.chain_id)
    st.caption("The local test chain uses pre-funded test accounts, not real cryptocurrency.")

tab_issue, tab_verify, tab_revoke, tab_about = st.tabs(
    ["Issue Certificate (University)", "Verify Certificate (Employer)", "Revoke Certificate (University)", "How it works"]
)

with tab_issue:
    st.subheader("Issue a new digital certificate")
    st.write("Enter synthetic/demo student information. Only the certificate ID and hash go on-chain.")
    with st.form("issue_form"):
        cert_id = st.text_input("Certificate ID", placeholder="UMT-AI-2026-001")
        student_name = st.text_input("Student name", placeholder="Ayesha Ahmed")
        student_id = st.text_input("Student ID", placeholder="FAKE-2026-001")
        degree = st.text_input("Degree / Program", placeholder="BS Artificial Intelligence")
        issue_date = st.date_input("Issue date", value=date.today())
        submitted = st.form_submit_button("Generate and issue certificate")

    if submitted:
        if not all([cert_id.strip(), student_name.strip(), student_id.strip(), degree.strip()]):
            st.error("Please complete all fields.")
        else:
            try:
                existing = contract.functions.getCertificate(cert_id.strip()).call()
                if existing[0]:
                    st.error("This certificate ID already exists. Use a new ID.")
                else:
                    payload = make_certificate_payload(
                        cert_id, student_name, student_id, degree, issue_date
                    )
                    digest = canonical_hash(payload)
                    tx_hash = contract.functions.issueCertificate(
                        cert_id.strip(), bytes.fromhex(digest)
                    ).transact({"from": admin_address})
                    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

                    certificate_file = {
                        "project": "Blockchain Certificate Verification Prototype",
                        "certificate": payload,
                        "sha256_hash": digest,
                        "note": "Keep this JSON file safe. It is used to verify the certificate."
                    }
                    file_bytes = json.dumps(
                        certificate_file, indent=2, ensure_ascii=False
                    ).encode("utf-8")

                    st.success("Certificate successfully registered on the local blockchain.")
                    col1, col2 = st.columns(2)
                    col1.metric("Transaction status", "Success")
                    col2.metric("Block number", receipt.blockNumber)
                    st.write("**Certificate fingerprint (SHA-256)**")
                    st.code(digest)
                    st.write("**Transaction hash**")
                    st.code(tx_hash.hex())
                    st.download_button(
                        "Download digital certificate record (JSON)",
                        data=file_bytes,
                        file_name=f"{cert_id.strip().replace('/', '-')}.json",
                        mime="application/json",
                    )
                    st.info(
                        "Give the downloaded JSON certificate file to the student. "
                        "The employer can upload that file in the Verify tab."
                    )
            except Exception as exc:
                st.error(f"Certificate issuance failed: {exc}")

with tab_verify:
    st.subheader("Verify a certificate")
    st.write("Upload the original JSON certificate record received from the student.")
    uploaded = st.file_uploader("Upload certificate JSON", type=["json"], key="verify_upload")

    if uploaded is not None:
        try:
            document = json.load(uploaded)
            payload = document["certificate"]
            supplied_hash = document["sha256_hash"]

            required = [
                "certificate_id", "student_name", "student_id",
                "degree_program", "issue_date", "salt"
            ]
            if not all(key in payload for key in required):
                raise ValueError("Certificate JSON is missing required fields.")

            recomputed_hash = canonical_hash(payload)
            chain_record = contract.functions.getCertificate(
                str(payload["certificate_id"])
            ).call()

            st.write("**Certificate details in uploaded file**")
            st.write({
                "Certificate ID": payload["certificate_id"],
                "Student name": payload["student_name"],
                "Student ID": payload["student_id"],
                "Degree": payload["degree_program"],
                "Issue date": payload["issue_date"],
            })

            if not chain_record[0]:
                st.error("INVALID: This certificate ID does not exist on the blockchain.")
            elif chain_record[4]:
                st.error("REVOKED: The university has revoked this certificate.")
            elif recomputed_hash != supplied_hash:
                st.error("INVALID: The uploaded certificate file has been altered.")
            elif bytes.fromhex(recomputed_hash) != chain_record[1]:
                st.error("INVALID: The certificate fingerprint does not match the blockchain record.")
            else:
                st.success("VERIFIED: The certificate is authentic and matches the blockchain record.")

            st.write("**Blockchain issuer**")
            st.code(chain_record[2])
            st.write("**Blockchain issue timestamp (UTC)**")
            if chain_record[3]:
                st.write(datetime.fromtimestamp(chain_record[3], tz=timezone.utc).isoformat())
            st.write("**Uploaded file hash**")
            st.code(recomputed_hash)
        except Exception as exc:
            st.error(f"Could not verify this file: {exc}")

with tab_revoke:
    st.subheader("Revoke a certificate")
    st.write("Only the university admin account can revoke a certificate in the smart contract.")
    revoke_id = st.text_input("Certificate ID to revoke", key="revoke_id")
    if st.button("Revoke certificate"):
        if not revoke_id.strip():
            st.error("Enter a certificate ID.")
        else:
            try:
                record = contract.functions.getCertificate(revoke_id.strip()).call()
                if not record[0]:
                    st.error("Certificate ID was not found.")
                elif record[4]:
                    st.warning("This certificate is already revoked.")
                else:
                    tx_hash = contract.functions.revokeCertificate(
                        revoke_id.strip()
                    ).transact({"from": admin_address})
                    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
                    st.success(f"Certificate {revoke_id.strip()} revoked successfully.")
                    st.write(f"Transaction: `{tx_hash.hex()}`")
                    st.write(f"Block: `{receipt.blockNumber}`")
            except Exception as exc:
                st.error(f"Revocation failed: {exc}")

with tab_about:
    st.subheader("Project design")
    st.markdown("""
    **On-chain data**
    - Certificate ID
    - SHA-256 certificate fingerprint
    - Issuer wallet address
    - Issue timestamp
    - Revocation status

    **Off-chain data**
    - Student name and ID
    - Degree/program
    - Issue date
    - Random salt and full certificate JSON file

    **Smart-contract functions**
    - `issueCertificate()` — registers a certificate fingerprint.
    - `getCertificate()` — reads the certificate record for verification.
    - `revokeCertificate()` — marks a certificate as revoked.

    **Why blockchain?** The university and an employer can independently check a
    tamper-evident record. The contract restricts issuing and revocation to the
    university admin address. A conventional database can also perform verification,
    but its records are controlled by one database operator rather than replicated
    across blockchain participants.
    """)

st.divider()
st.caption("Course: Blockchain Technology and Applications | UMT | Educational prototype")
