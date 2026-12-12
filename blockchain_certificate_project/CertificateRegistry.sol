// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @title CertificateRegistry
/// @notice Stores certificate fingerprints, not students' personal information.
contract CertificateRegistry {
    address public immutable universityAdmin;

    struct Certificate {
        bytes32 certificateHash;
        address issuer;
        uint256 issuedAt;
        bool exists;
        bool revoked;
    }

    mapping(string => Certificate) private certificates;

    event CertificateIssued(
        string indexed certificateId,
        bytes32 certificateHash,
        address indexed issuer,
        uint256 issuedAt
    );
    event CertificateRevoked(
        string indexed certificateId,
        address indexed revoker,
        uint256 revokedAt
    );

    modifier onlyAdmin() {
        require(msg.sender == universityAdmin, "Only university admin");
        _;
    }

    constructor() {
        universityAdmin = msg.sender;
    }

    function issueCertificate(
        string calldata certificateId,
        bytes32 certificateHash
    ) external onlyAdmin {
        require(bytes(certificateId).length > 0, "Empty certificate ID");
        require(certificateHash != bytes32(0), "Empty certificate hash");
        require(!certificates[certificateId].exists, "Certificate already exists");

        certificates[certificateId] = Certificate({
            certificateHash: certificateHash,
            issuer: msg.sender,
            issuedAt: block.timestamp,
            exists: true,
            revoked: false
        });

        emit CertificateIssued(
            certificateId,
            certificateHash,
            msg.sender,
            block.timestamp
        );
    }

    function revokeCertificate(string calldata certificateId) external onlyAdmin {
        require(certificates[certificateId].exists, "Certificate not found");
        require(!certificates[certificateId].revoked, "Already revoked");

        certificates[certificateId].revoked = true;
        emit CertificateRevoked(certificateId, msg.sender, block.timestamp);
    }

    function getCertificate(string calldata certificateId)
        external
        view
        returns (
            bool exists,
            bytes32 certificateHash,
            address issuer,
            uint256 issuedAt,
            bool revoked
        )
    {
        Certificate memory cert = certificates[certificateId];
        return (
            cert.exists,
            cert.certificateHash,
            cert.issuer,
            cert.issuedAt,
            cert.revoked
        );
    }
}
