"""
Module Status Panel
"""
import customtkinter as ctk
from typing import Dict, Any


class ModulePanel(ctk.CTkFrame):
    """Panel showing active modules and their progress"""

    def __init__(self, parent, main_window):
        super().__init__(parent)
        self.main_window = main_window
        self.module_widgets: Dict[str, Dict[str, Any]] = {}

        # Title
        title_frame = ctk.CTkFrame(self)
        title_frame.pack(fill="x", pady=5)

        ctk.CTkLabel(
            title_frame,
            text="Active Modules",
            font=("Arial", 14, "bold")
        ).pack(side="left", padx=5)

        self.active_count_label = ctk.CTkLabel(
            title_frame,
            text="(0/0 running)",
            font=("Arial", 12)
        )
        self.active_count_label.pack(side="left", padx=5)

        # Modules scrollable frame
        self.modules_frame = ctk.CTkScrollableFrame(self, height=200)
        self.modules_frame.pack(fill="both", expand=True, pady=5)

    def update_module_status(self, module_name: str, progress: Any):
        """Update module status display"""
        if module_name not in self.module_widgets:
            # Create new module widget
            module_frame = ctk.CTkFrame(self.modules_frame)
            module_frame.pack(fill="x", pady=2, padx=5)

            # Module name and status
            header_frame = ctk.CTkFrame(module_frame)
            header_frame.pack(fill="x")

            name_label = ctk.CTkLabel(
                header_frame,
                text=module_name,
                font=("Arial", 11, "bold")
            )
            name_label.pack(side="left", padx=5)

            status_label = ctk.CTkLabel(
                header_frame,
                text=progress.status.value.upper(),
                font=("Arial", 10)
            )
            status_label.pack(side="right", padx=5)

            # Progress bar
            progress_bar = ctk.CTkProgressBar(module_frame)
            progress_bar.pack(fill="x", padx=5, pady=2)

            # Findings count
            findings_label = ctk.CTkLabel(
                module_frame,
                text=f"Findings: 0",
                font=("Arial", 9)
            )
            findings_label.pack(anchor="w", padx=5)

            self.module_widgets[module_name] = {
                'frame': module_frame,
                'status_label': status_label,
                'progress_bar': progress_bar,
                'findings_label': findings_label
            }

        # Update existing widget
        widgets = self.module_widgets[module_name]
        widgets['status_label'].configure(text=progress.status.value.upper())

        # Update progress bar
        if progress.total > 0:
            progress_value = progress.current / progress.total
            widgets['progress_bar'].set(progress_value)
        else:
            widgets['progress_bar'].set(0)

        # Update findings count
        widgets['findings_label'].configure(text=f"Findings: {progress.findings_count}")

        # Update active count
        active = len([w for w in self.module_widgets.values()
                     if w['status_label'].cget('text') == 'RUNNING'])
        total = len(self.module_widgets)
        self.active_count_label.configure(text=f"({active}/{total} running)")
