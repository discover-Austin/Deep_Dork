"""
Main GUI Window - CustomTkinter Implementation
"""
import customtkinter as ctk
import asyncio
import threading
from typing import Optional, Dict, Any
import yaml
import os

from engine.storage import StorageManager
from engine.orchestrator import TaskOrchestrator
from gui.panels.project_panel import ProjectPanel
from gui.panels.module_panel import ModulePanel
from gui.panels.results_panel import ResultsPanel
from gui.panels.stats_panel import StatsPanel


class MainWindow(ctk.CTk):
    """Main application window"""

    def __init__(self):
        super().__init__()

        # Window configuration
        self.title("Security Intelligence Platform v1.0")
        self.geometry("1600x900")

        # Load configuration
        self.config = self._load_config()

        # Set theme
        ctk.set_appearance_mode(self.config['app']['theme'])
        ctk.set_default_color_theme("blue")

        # Initialize database and orchestrator
        self.storage = None
        self.orchestrator = None
        self.current_project = None
        self.current_scan = None

        # Create menu bar
        self._create_menu()

        # Create main layout
        self._create_layout()

        # Start async event loop in background thread
        self.loop = asyncio.new_event_loop()
        self.async_thread = threading.Thread(target=self._run_async_loop, daemon=True)
        self.async_thread.start()

        # Initialize async components
        asyncio.run_coroutine_threadsafe(self._initialize_async(), self.loop)

        # Protocol for window close
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML"""
        config_path = "config/default_config.yaml"
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        return {}

    def _create_menu(self):
        """Create menu bar"""
        # Note: CustomTkinter doesn't have native menu support
        # We'll use a frame with buttons instead
        menu_frame = ctk.CTkFrame(self, height=40, corner_radius=0)
        menu_frame.pack(fill="x", side="top")

        # File menu buttons
        ctk.CTkButton(
            menu_frame,
            text="New Project",
            width=100,
            command=self.new_project
        ).pack(side="left", padx=5, pady=5)

        ctk.CTkButton(
            menu_frame,
            text="Open Project",
            width=100,
            command=self.open_project
        ).pack(side="left", padx=5, pady=5)

        ctk.CTkButton(
            menu_frame,
            text="Settings",
            width=100,
            command=self.show_settings
        ).pack(side="left", padx=5, pady=5)

        ctk.CTkButton(
            menu_frame,
            text="Export",
            width=100,
            command=self.export_results
        ).pack(side="left", padx=5, pady=5)

        # Theme toggle
        self.theme_switch = ctk.CTkSwitch(
            menu_frame,
            text="Dark Mode",
            command=self.toggle_theme
        )
        self.theme_switch.pack(side="right", padx=10, pady=5)
        self.theme_switch.select() if self.config['app']['theme'] == 'dark' else self.theme_switch.deselect()

    def _create_layout(self):
        """Create main application layout"""
        # Main container
        main_container = ctk.CTkFrame(self, corner_radius=0)
        main_container.pack(fill="both", expand=True, padx=0, pady=0)

        # Left sidebar - Projects and Modules
        left_sidebar = ctk.CTkFrame(main_container, width=300, corner_radius=0)
        left_sidebar.pack(side="left", fill="y", padx=0, pady=0)
        left_sidebar.pack_propagate(False)

        # Project panel
        self.project_panel = ProjectPanel(left_sidebar, self)
        self.project_panel.pack(fill="both", expand=True, padx=5, pady=5)

        # Center - Target input and Module controls
        center_frame = ctk.CTkFrame(main_container, corner_radius=0)
        center_frame.pack(side="left", fill="both", expand=True, padx=0, pady=0)

        # Target input section
        target_frame = ctk.CTkFrame(center_frame)
        target_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(target_frame, text="Target:", font=("Arial", 14, "bold")).pack(side="left", padx=5)

        self.target_entry = ctk.CTkEntry(
            target_frame,
            placeholder_text="example.com or 1.2.3.4",
            width=400
        )
        self.target_entry.pack(side="left", padx=5, fill="x", expand=True)

        # Quick action buttons
        ctk.CTkButton(
            target_frame,
            text="Full Recon",
            width=100,
            command=lambda: self.start_scan("full")
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            target_frame,
            text="DNS Only",
            width=100,
            command=lambda: self.start_scan("dns")
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            target_frame,
            text="Web Only",
            width=100,
            command=lambda: self.start_scan("web")
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            target_frame,
            text="Secrets",
            width=100,
            fg_color="red",
            command=lambda: self.start_scan("secrets")
        ).pack(side="left", padx=2)

        # Module panel
        self.module_panel = ModulePanel(center_frame, self)
        self.module_panel.pack(fill="both", expand=True, padx=10, pady=5)

        # Results panel
        self.results_panel = ResultsPanel(center_frame, self)
        self.results_panel.pack(fill="both", expand=True, padx=10, pady=5)

        # Right sidebar - Statistics
        right_sidebar = ctk.CTkFrame(main_container, width=250, corner_radius=0)
        right_sidebar.pack(side="right", fill="y", padx=0, pady=0)
        right_sidebar.pack_propagate(False)

        # Stats panel
        self.stats_panel = StatsPanel(right_sidebar, self)
        self.stats_panel.pack(fill="both", expand=True, padx=5, pady=5)

        # Status bar at bottom
        self.status_bar = ctk.CTkFrame(self, height=30, corner_radius=0)
        self.status_bar.pack(fill="x", side="bottom")

        self.status_label = ctk.CTkLabel(
            self.status_bar,
            text="Ready",
            anchor="w"
        )
        self.status_label.pack(side="left", padx=10)

        self.stats_label = ctk.CTkLabel(
            self.status_bar,
            text="0 findings | 0 modules active",
            anchor="e"
        )
        self.stats_label.pack(side="right", padx=10)

    def _run_async_loop(self):
        """Run async event loop in background thread"""
        asyncio.set_event_loop(self.loop)
        self.loop.run_forever()

    async def _initialize_async(self):
        """Initialize async components"""
        # Initialize database
        self.storage = StorageManager(self.config['database']['path'])
        await self.storage.initialize()

        # Initialize orchestrator
        self.orchestrator = TaskOrchestrator(
            storage_manager=self.storage,
            max_workers=self.config['network']['max_workers'],
            callback=self.on_orchestrator_event
        )

        # Register all modules
        await self._register_modules()

        # Update status
        self.update_status("Initialized - Ready to scan")

    async def _register_modules(self):
        """Register all intelligence modules"""
        # Import and register all modules
        from modules.search.google_dorking import GoogleDorkingModule
        from modules.search.shodan import ShodanModule
        from modules.search.wayback import WaybackModule
        from modules.dns.subdomain_enum import SubdomainEnumModule
        from modules.dns.dns_records import DNSRecordsModule
        from modules.secrets.github_search import GitHubSearchModule
        from modules.secrets.secret_scanner import SecretScannerModule
        from modules.cloud.s3_hunter import S3HunterModule
        from modules.web.crawler import WebCrawlerModule
        from modules.web.tech_fingerprint import TechFingerprintModule
        from modules.network.port_scanner import PortScannerModule
        from modules.people.email_enum import EmailEnumModule
        from modules.threat.cve_correlation import CVECorrelationModule

        # Register modules
        modules = [
            GoogleDorkingModule(),
            ShodanModule(),
            WaybackModule(),
            SubdomainEnumModule(),
            DNSRecordsModule(),
            GitHubSearchModule(),
            SecretScannerModule(),
            S3HunterModule(),
            WebCrawlerModule(),
            TechFingerprintModule(),
            PortScannerModule(),
            EmailEnumModule(),
            CVECorrelationModule(),
        ]

        for module in modules:
            self.orchestrator.register_module(module)
            # Configure module from config
            if module.name in self.config['modules']:
                module_config = self.config['modules'][module.name]
                self.orchestrator.configure_module(module.name, module_config)

    def on_orchestrator_event(self, event_type: str, data: Dict[str, Any]):
        """Handle orchestrator events"""
        if event_type == 'finding_added':
            self.results_panel.add_finding(data['finding'])
            self.stats_panel.update_stats()
        elif event_type == 'module_started':
            self.module_panel.update_module_status(data['module'], data['progress'])
        elif event_type == 'module_completed':
            self.module_panel.update_module_status(data['module'], data['progress'])
        elif event_type == 'scan_completed':
            self.update_status("Scan completed")

    def start_scan(self, scan_type: str):
        """Start a new scan"""
        target = self.target_entry.get().strip()

        if not target:
            self.show_error("Please enter a target")
            return

        # Determine which modules to enable based on scan type
        if scan_type == "full":
            enabled_modules = self.orchestrator.get_all_modules()
        elif scan_type == "dns":
            enabled_modules = [m for m in self.orchestrator.get_all_modules()
                             if 'dns' in m.lower() or 'subdomain' in m.lower()]
        elif scan_type == "web":
            enabled_modules = [m for m in self.orchestrator.get_all_modules()
                             if 'web' in m.lower() or 'crawler' in m.lower()]
        elif scan_type == "secrets":
            enabled_modules = [m for m in self.orchestrator.get_all_modules()
                             if 'secret' in m.lower() or 'github' in m.lower()]
        else:
            enabled_modules = []

        # Create scan in database and start
        asyncio.run_coroutine_threadsafe(
            self._start_scan_async(target, enabled_modules),
            self.loop
        )

    async def _start_scan_async(self, target: str, enabled_modules: list):
        """Start scan asynchronously"""
        # Create target in database
        from modules.base import Target, Scan

        target_obj = Target(target=target, type="domain")
        target_id = await self.storage.create_target(target_obj)

        # Create scan
        scan = Scan(
            target_id=target_id,
            enabled_modules=enabled_modules
        )
        scan_id = await self.storage.create_scan(scan)
        self.current_scan = scan_id

        # Start orchestrator
        await self.orchestrator.run_scan(target, scan_id, enabled_modules)

    def new_project(self):
        """Create new project"""
        self.project_panel.create_project()

    def open_project(self):
        """Open existing project"""
        self.project_panel.load_projects()

    def show_settings(self):
        """Show settings dialog"""
        # Would open a settings window
        self.show_info("Settings dialog coming soon")

    def export_results(self):
        """Export scan results"""
        # Would open export dialog
        self.show_info("Export functionality coming soon")

    def toggle_theme(self):
        """Toggle dark/light theme"""
        if self.theme_switch.get():
            ctk.set_appearance_mode("dark")
        else:
            ctk.set_appearance_mode("light")

    def update_status(self, message: str):
        """Update status bar"""
        self.status_label.configure(text=message)

    def show_error(self, message: str):
        """Show error message"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Error")
        dialog.geometry("400x150")

        ctk.CTkLabel(dialog, text=message, wraplength=350).pack(pady=20)
        ctk.CTkButton(dialog, text="OK", command=dialog.destroy).pack(pady=10)

    def show_info(self, message: str):
        """Show info message"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Information")
        dialog.geometry("400x150")

        ctk.CTkLabel(dialog, text=message, wraplength=350).pack(pady=20)
        ctk.CTkButton(dialog, text="OK", command=dialog.destroy).pack(pady=10)

    def on_closing(self):
        """Handle window close"""
        # Stop async loop
        if self.orchestrator:
            asyncio.run_coroutine_threadsafe(self.orchestrator.stop_all(), self.loop)

        self.loop.call_soon_threadsafe(self.loop.stop)
        self.destroy()


def main():
    """Main entry point"""
    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
