"""
Results Panel with Finding Display
"""
import customtkinter as ctk
from tkinter import ttk
from modules.base import Finding
from typing import List, Optional


class ResultsPanel(ctk.CTkFrame):
    """Panel displaying scan results"""

    def __init__(self, parent, main_window):
        super().__init__(parent)
        self.main_window = main_window
        self.findings: List[Finding] = []
        self.filtered_findings: List[Finding] = []
        self.selected_finding: Optional[Finding] = None

        # Title and filters
        header_frame = ctk.CTkFrame(self)
        header_frame.pack(fill="x", pady=5)

        ctk.CTkLabel(
            header_frame,
            text="Results",
            font=("Arial", 14, "bold")
        ).pack(side="left", padx=5)

        # Severity filters
        self.filter_var = ctk.StringVar(value="All")

        ctk.CTkLabel(header_frame, text="Filter:").pack(side="left", padx=10)

        for severity in ["All", "Critical", "High", "Medium", "Low", "Info"]:
            ctk.CTkRadioButton(
                header_frame,
                text=severity,
                variable=self.filter_var,
                value=severity,
                command=self.apply_filter
            ).pack(side="left", padx=2)

        # Search
        self.search_entry = ctk.CTkEntry(
            header_frame,
            placeholder_text="Search...",
            width=200
        )
        self.search_entry.pack(side="right", padx=5)
        self.search_entry.bind('<KeyRelease>', lambda e: self.apply_filter())

        # Results table using ttk Treeview
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, pady=5)

        # Treeview
        columns = ("Type", "Target", "Value", "Severity", "Source")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="tree headings", height=10)

        # Configure columns
        self.tree.column("#0", width=30)
        self.tree.heading("#0", text="")

        for col in columns:
            self.tree.column(col, width=150)
            self.tree.heading(col, text=col)

        # Scrollbars
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Bind selection
        self.tree.bind('<<TreeviewSelect>>', self.on_select)

        # Details panel
        self.details_frame = ctk.CTkFrame(self)
        self.details_frame.pack(fill="x", pady=5)

        ctk.CTkLabel(
            self.details_frame,
            text="Details",
            font=("Arial", 12, "bold")
        ).pack(anchor="w", padx=5, pady=5)

        self.details_text = ctk.CTkTextbox(self.details_frame, height=100)
        self.details_text.pack(fill="x", padx=5, pady=5)

    def add_finding(self, finding: Finding):
        """Add a new finding to the results"""
        self.findings.append(finding)
        self.apply_filter()

    def apply_filter(self):
        """Apply severity and search filters"""
        filter_severity = self.filter_var.get().lower()
        search_term = self.search_entry.get().lower()

        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Filter findings
        self.filtered_findings = []
        for finding in self.findings:
            # Severity filter
            if filter_severity != "all" and finding.severity != filter_severity:
                continue

            # Search filter
            if search_term and search_term not in finding.value.lower() and search_term not in finding.type.lower():
                continue

            self.filtered_findings.append(finding)

            # Add to tree
            severity_color = self._get_severity_color(finding.severity)
            self.tree.insert(
                "",
                "end",
                values=(
                    finding.type,
                    finding.target[:30],
                    finding.value[:50],
                    finding.severity.upper(),
                    finding.source
                ),
                tags=(severity_color,)
            )

        # Configure tag colors
        self.tree.tag_configure("critical", foreground="red")
        self.tree.tag_configure("high", foreground="orange")
        self.tree.tag_configure("medium", foreground="yellow")
        self.tree.tag_configure("low", foreground="blue")
        self.tree.tag_configure("info", foreground="gray")

    def on_select(self, event):
        """Handle finding selection"""
        selection = self.tree.selection()
        if selection:
            item = selection[0]
            index = self.tree.index(item)

            if index < len(self.filtered_findings):
                finding = self.filtered_findings[index]
                self.show_details(finding)

    def show_details(self, finding: Finding):
        """Show finding details"""
        self.selected_finding = finding

        details = f"""Type: {finding.type}
Target: {finding.target}
Value: {finding.value}
Source: {finding.source}
Severity: {finding.severity.upper()}
Timestamp: {finding.timestamp}

Metadata:
"""

        for key, value in finding.metadata.items():
            details += f"  {key}: {value}\n"

        self.details_text.delete("1.0", "end")
        self.details_text.insert("1.0", details)

    def _get_severity_color(self, severity: str) -> str:
        """Get color tag for severity"""
        return severity.lower()
