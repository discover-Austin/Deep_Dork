"""
Statistics Dashboard Panel
"""
import customtkinter as ctk
from typing import Dict


class StatsPanel(ctk.CTkFrame):
    """Statistics and metrics display"""

    def __init__(self, parent, main_window):
        super().__init__(parent)
        self.main_window = main_window

        # Title
        ctk.CTkLabel(
            self,
            text="Statistics",
            font=("Arial", 14, "bold")
        ).pack(pady=10)

        # Total findings
        self.total_frame = ctk.CTkFrame(self)
        self.total_frame.pack(fill="x", pady=5, padx=10)

        ctk.CTkLabel(
            self.total_frame,
            text="Total Findings",
            font=("Arial", 12)
        ).pack(anchor="w", padx=5)

        self.total_label = ctk.CTkLabel(
            self.total_frame,
            text="0",
            font=("Arial", 24, "bold")
        )
        self.total_label.pack(pady=5)

        # Severity breakdown
        ctk.CTkLabel(
            self,
            text="By Severity",
            font=("Arial", 12, "bold")
        ).pack(pady=10)

        self.severity_labels: Dict[str, ctk.CTkLabel] = {}

        for severity in ["Critical", "High", "Medium", "Low", "Info"]:
            frame = ctk.CTkFrame(self)
            frame.pack(fill="x", pady=2, padx=10)

            ctk.CTkLabel(
                frame,
                text=f"{severity}:",
                width=80,
                anchor="w"
            ).pack(side="left", padx=5)

            count_label = ctk.CTkLabel(
                frame,
                text="0",
                anchor="e"
            )
            count_label.pack(side="right", padx=5)

            self.severity_labels[severity.lower()] = count_label

        # Type breakdown
        ctk.CTkLabel(
            self,
            text="Top Types",
            font=("Arial", 12, "bold")
        ).pack(pady=10)

        self.types_frame = ctk.CTkScrollableFrame(self, height=200)
        self.types_frame.pack(fill="both", expand=True, pady=5, padx=10)

    def update_stats(self):
        """Update statistics from findings"""
        if not hasattr(self.main_window, 'results_panel'):
            return

        findings = self.main_window.results_panel.findings

        # Total
        self.total_label.configure(text=str(len(findings)))

        # By severity
        severity_counts = {
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0,
            "info": 0
        }

        type_counts = {}

        for finding in findings:
            severity_counts[finding.severity] = severity_counts.get(finding.severity, 0) + 1
            type_counts[finding.type] = type_counts.get(finding.type, 0) + 1

        # Update severity labels
        for severity, count in severity_counts.items():
            if severity in self.severity_labels:
                self.severity_labels[severity].configure(text=str(count))

        # Update top types
        for widget in self.types_frame.winfo_children():
            widget.destroy()

        # Show top 10 types
        sorted_types = sorted(type_counts.items(), key=lambda x: x[1], reverse=True)[:10]

        for type_name, count in sorted_types:
            frame = ctk.CTkFrame(self.types_frame)
            frame.pack(fill="x", pady=1)

            ctk.CTkLabel(
                frame,
                text=type_name,
                anchor="w"
            ).pack(side="left", padx=5)

            ctk.CTkLabel(
                frame,
                text=str(count),
                anchor="e"
            ).pack(side="right", padx=5)
