"""
Correlation Engine - Cross-reference findings and build relationships
"""
from typing import List, Dict, Any
from modules.base import Finding, Relationship
import networkx as nx
from urllib.parse import urlparse
import re


class CorrelationEngine:
    """Engine for correlating findings and building relationship graph"""

    def __init__(self, storage_manager, min_confidence: float = 0.6):
        self.storage = storage_manager
        self.min_confidence = min_confidence
        self.graph = nx.DiGraph()

    async def correlate_findings(self, scan_id: int):
        """
        Correlate all findings from a scan

        Args:
            scan_id: Scan ID to correlate findings for
        """
        findings = await self.storage.get_findings(scan_id=scan_id)

        # Build correlation rules
        relationships = []

        for i, finding1 in enumerate(findings):
            for finding2 in findings[i+1:]:
                relationship = self._find_relationship(finding1, finding2)

                if relationship and relationship.confidence >= self.min_confidence:
                    relationships.append(relationship)

        # Store relationships
        for relationship in relationships:
            await self.storage.add_relationship(relationship)

        return relationships

    def _find_relationship(self, f1: Finding, f2: Finding) -> Relationship:
        """
        Find relationship between two findings

        Args:
            f1: First finding
            f2: Second finding

        Returns:
            Relationship object or None
        """
        # Rule 1: Subdomain relationship
        if f1.type == "subdomain" and f2.type == "subdomain":
            if self._is_subdomain_of(f1.value, f2.value):
                return Relationship(
                    finding_id_1=f1.id,
                    finding_id_2=f2.id,
                    relationship_type="subdomain_of",
                    confidence=1.0,
                    metadata={"parent": f2.value, "child": f1.value}
                )

        # Rule 2: IP resolution
        if f1.type == "subdomain" and f2.type == "dns_record":
            if "A:" in f2.value or "AAAA:" in f2.value:
                return Relationship(
                    finding_id_1=f1.id,
                    finding_id_2=f2.id,
                    relationship_type="resolves_to",
                    confidence=0.9,
                    metadata={"domain": f1.value, "ip": f2.value}
                )

        # Rule 3: Same certificate (SSL)
        if f1.type == "ssl_certificate" and f2.type == "ssl_certificate":
            if f1.metadata.get('issuer') == f2.metadata.get('issuer'):
                return Relationship(
                    finding_id_1=f1.id,
                    finding_id_2=f2.id,
                    relationship_type="same_certificate",
                    confidence=0.8,
                    metadata={"issuer": f1.metadata.get('issuer')}
                )

        # Rule 4: Technology correlation
        if f1.type == "technology" and f2.type == "technology":
            # Technologies found on same target
            if f1.target == f2.target:
                return Relationship(
                    finding_id_1=f1.id,
                    finding_id_2=f2.id,
                    relationship_type="same_technology_stack",
                    confidence=0.7,
                    metadata={"target": f1.target}
                )

        # Rule 5: Code reference (e.g., subdomain mentioned in code)
        if f1.type == "github_code" and f2.type == "subdomain":
            if f2.value in f1.metadata.get('path', ''):
                return Relationship(
                    finding_id_1=f1.id,
                    finding_id_2=f2.id,
                    relationship_type="code_references",
                    confidence=0.75,
                    metadata={"code_location": f1.value}
                )

        # Rule 6: Email and breach correlation
        if f1.type == "email" and f2.type == "breach":
            if f1.value in f2.target:
                return Relationship(
                    finding_id_1=f1.id,
                    finding_id_2=f2.id,
                    relationship_type="email_in_breach",
                    confidence=1.0,
                    metadata={"breach": f2.value}
                )

        # Rule 7: S3 bucket and subdomain
        if f1.type == "s3_bucket" and f2.type == "subdomain":
            # Check if bucket name contains subdomain parts
            if self._has_name_similarity(f1.value, f2.value):
                return Relationship(
                    finding_id_1=f1.id,
                    finding_id_2=f2.id,
                    relationship_type="similar_naming",
                    confidence=0.65,
                    metadata={}
                )

        return None

    def _is_subdomain_of(self, subdomain: str, domain: str) -> bool:
        """Check if subdomain is a subdomain of domain"""
        return subdomain.endswith('.' + domain)

    def _has_name_similarity(self, name1: str, name2: str) -> bool:
        """Check if two names have similarity"""
        # Remove TLD and special chars
        name1_clean = re.sub(r'[^a-zA-Z0-9]', '', name1.split('.')[0]).lower()
        name2_clean = re.sub(r'[^a-zA-Z0-9]', '', name2.split('.')[0]).lower()

        # Check if one contains the other
        return name1_clean in name2_clean or name2_clean in name1_clean

    async def build_graph(self, scan_id: int) -> nx.DiGraph:
        """
        Build NetworkX graph from findings and relationships

        Args:
            scan_id: Scan ID

        Returns:
            NetworkX directed graph
        """
        self.graph.clear()

        # Get findings
        findings = await self.storage.get_findings(scan_id=scan_id)

        # Add nodes
        for finding in findings:
            self.graph.add_node(
                finding.id,
                type=finding.type,
                value=finding.value,
                severity=finding.severity,
                source=finding.source
            )

        # Get relationships
        relationships = await self.storage.get_relationships()

        # Add edges
        for rel in relationships:
            self.graph.add_edge(
                rel.finding_id_1,
                rel.finding_id_2,
                relationship=rel.relationship_type,
                confidence=rel.confidence
            )

        return self.graph

    def get_graph_stats(self) -> Dict[str, Any]:
        """Get statistics about the relationship graph"""
        return {
            'nodes': self.graph.number_of_nodes(),
            'edges': self.graph.number_of_edges(),
            'connected_components': nx.number_weakly_connected_components(self.graph),
            'density': nx.density(self.graph)
        }
