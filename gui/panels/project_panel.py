"""
Project Management Panel
"""
import customtkinter as ctk
import asyncio
from typing import Optional
from modules.base import Project


class ProjectPanel(ctk.CTkFrame):
    """Panel for managing projects"""

    def __init__(self, parent, main_window):
        super().__init__(parent)
        self.main_window = main_window

        # Title
        title_label = ctk.CTkLabel(
            self,
            text="Projects",
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=10)

        # Create project button
        create_btn = ctk.CTkButton(
            self,
            text="+ New Project",
            command=self.create_project
        )
        create_btn.pack(pady=5, padx=10, fill="x")

        # Projects list
        self.projects_frame = ctk.CTkScrollableFrame(self)
        self.projects_frame.pack(fill="both", expand=True, pady=10, padx=10)

        # Load projects
        self.load_projects()

    def create_project(self):
        """Create new project dialog"""
        dialog = ctk.CTkToplevel(self.main_window)
        dialog.title("New Project")
        dialog.geometry("400x200")

        ctk.CTkLabel(dialog, text="Project Name:").pack(pady=10)

        name_entry = ctk.CTkEntry(dialog, width=300)
        name_entry.pack(pady=5)

        ctk.CTkLabel(dialog, text="Description:").pack(pady=10)

        desc_entry = ctk.CTkEntry(dialog, width=300)
        desc_entry.pack(pady=5)

        def save_project():
            name = name_entry.get().strip()
            desc = desc_entry.get().strip()

            if name:
                asyncio.run_coroutine_threadsafe(
                    self._create_project_async(name, desc),
                    self.main_window.loop
                )
                dialog.destroy()
                self.load_projects()

        ctk.CTkButton(dialog, text="Create", command=save_project).pack(pady=20)

    async def _create_project_async(self, name: str, description: str):
        """Create project in database"""
        project = Project(name=name, description=description)
        await self.main_window.storage.create_project(project)

    def load_projects(self):
        """Load projects from database"""
        asyncio.run_coroutine_threadsafe(
            self._load_projects_async(),
            self.main_window.loop
        )

    async def _load_projects_async(self):
        """Load projects asynchronously"""
        if not self.main_window.storage:
            return

        projects = await self.main_window.storage.get_projects()

        # Clear existing
        for widget in self.projects_frame.winfo_children():
            widget.destroy()

        # Add project buttons
        for project in projects:
            project_btn = ctk.CTkButton(
                self.projects_frame,
                text=project.name,
                anchor="w",
                command=lambda p=project: self.select_project(p)
            )
            project_btn.pack(fill="x", pady=2)

    def select_project(self, project: Project):
        """Select a project"""
        self.main_window.current_project = project
        self.main_window.update_status(f"Project: {project.name}")
