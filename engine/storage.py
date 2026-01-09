"""
Database storage layer using SQLite
"""
import aiosqlite
import json
import os
from typing import List, Optional, Dict, Any
from datetime import datetime
from modules.base import Finding, Relationship, Target, Scan, Project


class StorageManager:
    """Manages all database operations"""

    def __init__(self, db_path: str = "data/intelligence.db"):
        self.db_path = db_path
        self.conn: Optional[aiosqlite.Connection] = None

    async def initialize(self):
        """Initialize database and create tables"""
        # Ensure directory exists
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        self.conn = await aiosqlite.connect(self.db_path)
        self.conn.row_factory = aiosqlite.Row

        await self._create_tables()
        await self._create_indexes()

    async def _create_tables(self):
        """Create database tables"""
        await self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS targets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER,
                target TEXT NOT NULL,
                type TEXT NOT NULL,
                metadata TEXT,
                FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                target_id INTEGER NOT NULL,
                started_at TEXT NOT NULL,
                completed_at TEXT,
                status TEXT NOT NULL,
                enabled_modules TEXT,
                findings_count INTEGER DEFAULT 0,
                FOREIGN KEY (target_id) REFERENCES targets(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS findings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scan_id INTEGER NOT NULL,
                type TEXT NOT NULL,
                target TEXT NOT NULL,
                value TEXT NOT NULL,
                source TEXT NOT NULL,
                severity TEXT NOT NULL,
                metadata TEXT,
                timestamp TEXT NOT NULL,
                false_positive INTEGER DEFAULT 0,
                notes TEXT,
                FOREIGN KEY (scan_id) REFERENCES scans(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS relationships (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                finding_id_1 INTEGER NOT NULL,
                finding_id_2 INTEGER NOT NULL,
                relationship_type TEXT NOT NULL,
                confidence REAL NOT NULL,
                metadata TEXT,
                FOREIGN KEY (finding_id_1) REFERENCES findings(id) ON DELETE CASCADE,
                FOREIGN KEY (finding_id_2) REFERENCES findings(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS workflows (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT,
                workflow_data TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
        """)
        await self.conn.commit()

    async def _create_indexes(self):
        """Create database indexes for performance"""
        await self.conn.executescript("""
            CREATE INDEX IF NOT EXISTS idx_findings_severity ON findings(severity);
            CREATE INDEX IF NOT EXISTS idx_findings_type ON findings(type);
            CREATE INDEX IF NOT EXISTS idx_findings_scan ON findings(scan_id);
            CREATE INDEX IF NOT EXISTS idx_findings_timestamp ON findings(timestamp);
            CREATE INDEX IF NOT EXISTS idx_findings_false_positive ON findings(false_positive);
            CREATE INDEX IF NOT EXISTS idx_relationships_finding1 ON relationships(finding_id_1);
            CREATE INDEX IF NOT EXISTS idx_relationships_finding2 ON relationships(finding_id_2);
            CREATE INDEX IF NOT EXISTS idx_scans_target ON scans(target_id);
            CREATE INDEX IF NOT EXISTS idx_targets_project ON targets(project_id);
        """)
        await self.conn.commit()

    # Project Operations
    async def create_project(self, project: Project) -> int:
        """Create a new project"""
        cursor = await self.conn.execute(
            """INSERT INTO projects (name, description, created_at, updated_at)
               VALUES (?, ?, ?, ?)""",
            (project.name, project.description, project.created_at, project.updated_at)
        )
        await self.conn.commit()
        return cursor.lastrowid

    async def get_projects(self) -> List[Project]:
        """Get all projects"""
        cursor = await self.conn.execute("SELECT * FROM projects ORDER BY updated_at DESC")
        rows = await cursor.fetchall()
        return [Project(
            id=row['id'],
            name=row['name'],
            description=row['description'],
            created_at=row['created_at'],
            updated_at=row['updated_at']
        ) for row in rows]

    async def get_project(self, project_id: int) -> Optional[Project]:
        """Get a specific project"""
        cursor = await self.conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
        row = await cursor.fetchone()
        if row:
            return Project(
                id=row['id'],
                name=row['name'],
                description=row['description'],
                created_at=row['created_at'],
                updated_at=row['updated_at']
            )
        return None

    async def update_project(self, project: Project):
        """Update a project"""
        project.updated_at = datetime.now().isoformat()
        await self.conn.execute(
            """UPDATE projects SET name = ?, description = ?, updated_at = ?
               WHERE id = ?""",
            (project.name, project.description, project.updated_at, project.id)
        )
        await self.conn.commit()

    async def delete_project(self, project_id: int):
        """Delete a project and all associated data"""
        await self.conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        await self.conn.commit()

    # Target Operations
    async def create_target(self, target: Target) -> int:
        """Create a new target"""
        cursor = await self.conn.execute(
            """INSERT INTO targets (project_id, target, type, metadata)
               VALUES (?, ?, ?, ?)""",
            (target.project_id, target.target, target.type, json.dumps(target.metadata))
        )
        await self.conn.commit()
        return cursor.lastrowid

    async def get_targets(self, project_id: Optional[int] = None) -> List[Target]:
        """Get targets, optionally filtered by project"""
        if project_id:
            cursor = await self.conn.execute(
                "SELECT * FROM targets WHERE project_id = ?", (project_id,)
            )
        else:
            cursor = await self.conn.execute("SELECT * FROM targets")

        rows = await cursor.fetchall()
        return [Target(
            id=row['id'],
            project_id=row['project_id'],
            target=row['target'],
            type=row['type'],
            metadata=json.loads(row['metadata']) if row['metadata'] else {}
        ) for row in rows]

    # Scan Operations
    async def create_scan(self, scan: Scan) -> int:
        """Create a new scan"""
        cursor = await self.conn.execute(
            """INSERT INTO scans (target_id, started_at, status, enabled_modules)
               VALUES (?, ?, ?, ?)""",
            (scan.target_id, scan.started_at, scan.status,
             json.dumps(scan.enabled_modules))
        )
        await self.conn.commit()
        return cursor.lastrowid

    async def update_scan(self, scan: Scan):
        """Update scan status"""
        await self.conn.execute(
            """UPDATE scans SET status = ?, completed_at = ?, findings_count = ?
               WHERE id = ?""",
            (scan.status, scan.completed_at, scan.findings_count, scan.id)
        )
        await self.conn.commit()

    async def get_scans(self, target_id: Optional[int] = None) -> List[Scan]:
        """Get scans, optionally filtered by target"""
        if target_id:
            cursor = await self.conn.execute(
                "SELECT * FROM scans WHERE target_id = ? ORDER BY started_at DESC",
                (target_id,)
            )
        else:
            cursor = await self.conn.execute("SELECT * FROM scans ORDER BY started_at DESC")

        rows = await cursor.fetchall()
        return [Scan(
            id=row['id'],
            target_id=row['target_id'],
            started_at=row['started_at'],
            completed_at=row['completed_at'],
            status=row['status'],
            enabled_modules=json.loads(row['enabled_modules']) if row['enabled_modules'] else [],
            findings_count=row['findings_count']
        ) for row in rows]

    async def get_scan(self, scan_id: int) -> Optional[Scan]:
        """Get a specific scan"""
        cursor = await self.conn.execute("SELECT * FROM scans WHERE id = ?", (scan_id,))
        row = await cursor.fetchone()
        if row:
            return Scan(
                id=row['id'],
                target_id=row['target_id'],
                started_at=row['started_at'],
                completed_at=row['completed_at'],
                status=row['status'],
                enabled_modules=json.loads(row['enabled_modules']) if row['enabled_modules'] else [],
                findings_count=row['findings_count']
            )
        return None

    # Finding Operations
    async def add_finding(self, finding: Finding) -> int:
        """Add a new finding"""
        cursor = await self.conn.execute(
            """INSERT INTO findings (scan_id, type, target, value, source, severity,
               metadata, timestamp, false_positive, notes)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (finding.scan_id, finding.type, finding.target, finding.value,
             finding.source, finding.severity, json.dumps(finding.metadata),
             finding.timestamp, int(finding.false_positive), finding.notes)
        )
        await self.conn.commit()

        # Update scan findings count
        await self.conn.execute(
            "UPDATE scans SET findings_count = findings_count + 1 WHERE id = ?",
            (finding.scan_id,)
        )
        await self.conn.commit()

        return cursor.lastrowid

    async def get_findings(
        self,
        scan_id: Optional[int] = None,
        severity: Optional[str] = None,
        finding_type: Optional[str] = None,
        limit: Optional[int] = None,
        offset: int = 0
    ) -> List[Finding]:
        """Get findings with optional filters"""
        query = "SELECT * FROM findings WHERE 1=1"
        params = []

        if scan_id:
            query += " AND scan_id = ?"
            params.append(scan_id)
        if severity:
            query += " AND severity = ?"
            params.append(severity)
        if finding_type:
            query += " AND type = ?"
            params.append(finding_type)

        query += " ORDER BY timestamp DESC"

        if limit:
            query += f" LIMIT {limit} OFFSET {offset}"

        cursor = await self.conn.execute(query, params)
        rows = await cursor.fetchall()

        return [Finding(
            id=row['id'],
            scan_id=row['scan_id'],
            type=row['type'],
            target=row['target'],
            value=row['value'],
            source=row['source'],
            severity=row['severity'],
            metadata=json.loads(row['metadata']) if row['metadata'] else {},
            timestamp=row['timestamp'],
            false_positive=bool(row['false_positive']),
            notes=row['notes'] or ""
        ) for row in rows]

    async def update_finding(self, finding: Finding):
        """Update a finding"""
        await self.conn.execute(
            """UPDATE findings SET false_positive = ?, notes = ? WHERE id = ?""",
            (int(finding.false_positive), finding.notes, finding.id)
        )
        await self.conn.commit()

    async def get_finding_by_id(self, finding_id: int) -> Optional[Finding]:
        """Get a specific finding"""
        cursor = await self.conn.execute("SELECT * FROM findings WHERE id = ?", (finding_id,))
        row = await cursor.fetchone()
        if row:
            return Finding(
                id=row['id'],
                scan_id=row['scan_id'],
                type=row['type'],
                target=row['target'],
                value=row['value'],
                source=row['source'],
                severity=row['severity'],
                metadata=json.loads(row['metadata']) if row['metadata'] else {},
                timestamp=row['timestamp'],
                false_positive=bool(row['false_positive']),
                notes=row['notes'] or ""
            )
        return None

    # Relationship Operations
    async def add_relationship(self, relationship: Relationship) -> int:
        """Add a new relationship between findings"""
        cursor = await self.conn.execute(
            """INSERT INTO relationships (finding_id_1, finding_id_2, relationship_type,
               confidence, metadata) VALUES (?, ?, ?, ?, ?)""",
            (relationship.finding_id_1, relationship.finding_id_2,
             relationship.relationship_type, relationship.confidence,
             json.dumps(relationship.metadata))
        )
        await self.conn.commit()
        return cursor.lastrowid

    async def get_relationships(
        self,
        finding_id: Optional[int] = None
    ) -> List[Relationship]:
        """Get relationships, optionally for a specific finding"""
        if finding_id:
            cursor = await self.conn.execute(
                """SELECT * FROM relationships
                   WHERE finding_id_1 = ? OR finding_id_2 = ?""",
                (finding_id, finding_id)
            )
        else:
            cursor = await self.conn.execute("SELECT * FROM relationships")

        rows = await cursor.fetchall()
        return [Relationship(
            id=row['id'],
            finding_id_1=row['finding_id_1'],
            finding_id_2=row['finding_id_2'],
            relationship_type=row['relationship_type'],
            confidence=row['confidence'],
            metadata=json.loads(row['metadata']) if row['metadata'] else {}
        ) for row in rows]

    # Statistics
    async def get_scan_statistics(self, scan_id: int) -> Dict[str, Any]:
        """Get statistics for a scan"""
        stats = {}

        # Total findings
        cursor = await self.conn.execute(
            "SELECT COUNT(*) as count FROM findings WHERE scan_id = ?", (scan_id,)
        )
        row = await cursor.fetchone()
        stats['total_findings'] = row['count']

        # By severity
        cursor = await self.conn.execute(
            """SELECT severity, COUNT(*) as count FROM findings
               WHERE scan_id = ? GROUP BY severity""",
            (scan_id,)
        )
        rows = await cursor.fetchall()
        stats['by_severity'] = {row['severity']: row['count'] for row in rows}

        # By type
        cursor = await self.conn.execute(
            """SELECT type, COUNT(*) as count FROM findings
               WHERE scan_id = ? GROUP BY type""",
            (scan_id,)
        )
        rows = await cursor.fetchall()
        stats['by_type'] = {row['type']: row['count'] for row in rows}

        return stats

    async def close(self):
        """Close database connection"""
        if self.conn:
            await self.conn.close()

    async def vacuum(self):
        """Optimize database"""
        await self.conn.execute("VACUUM")
        await self.conn.commit()
