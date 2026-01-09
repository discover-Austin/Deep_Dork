"""
Orchestration engine for managing module execution
"""
import asyncio
from typing import List, Dict, Any, Optional, Callable
from datetime import datetime
import logging
from modules.base import (
    IIntelligenceModule, Finding, ModuleStatus, Scan
)
from utils.rate_limiter import ModuleRateLimiter


class TaskOrchestrator:
    """
    Orchestrates execution of intelligence modules with:
    - Concurrent task queue
    - Real-time progress tracking
    - Result callbacks to GUI
    - Module lifecycle management
    """

    def __init__(
        self,
        storage_manager,
        max_workers: int = 50,
        callback: Optional[Callable] = None
    ):
        self.storage = storage_manager
        self.max_workers = max_workers
        self.callback = callback
        self.modules: Dict[str, IIntelligenceModule] = {}
        self.active_tasks: Dict[str, asyncio.Task] = {}
        self.rate_limiter = ModuleRateLimiter()
        self.running = False
        self.logger = logging.getLogger(__name__)

    def register_module(self, module: IIntelligenceModule):
        """Register an intelligence module"""
        self.modules[module.name] = module
        self.logger.info(f"Registered module: {module.name}")

    def configure_module(self, module_name: str, config: Dict[str, Any]) -> bool:
        """Configure a specific module"""
        if module_name in self.modules:
            module = self.modules[module_name]
            success = module.configure(config)
            if success:
                # Register rate limiter for this module
                rate_limit = config.get('rate_limit', 1.0)
                self.rate_limiter.register(module_name, rate_limit)
            return success
        return False

    async def run_scan(
        self,
        target: str,
        scan_id: int,
        enabled_modules: List[str]
    ):
        """
        Execute a scan with selected modules

        Args:
            target: Target to scan
            scan_id: Database ID of the scan
            enabled_modules: List of module names to run
        """
        self.running = True
        scan = await self.storage.get_scan(scan_id)

        if not scan:
            self.logger.error(f"Scan {scan_id} not found")
            return

        # Filter to enabled modules
        modules_to_run = [
            self.modules[name] for name in enabled_modules
            if name in self.modules
        ]

        if not modules_to_run:
            self.logger.warning("No modules to run")
            return

        self.logger.info(f"Starting scan {scan_id} with {len(modules_to_run)} modules")

        # Create tasks for all modules
        tasks = []
        for module in modules_to_run:
            task = asyncio.create_task(
                self._run_module(module, target, scan_id)
            )
            tasks.append(task)
            self.active_tasks[module.name] = task

        # Wait for all modules to complete
        try:
            await asyncio.gather(*tasks, return_exceptions=True)
        except Exception as e:
            self.logger.error(f"Error during scan: {e}")

        # Update scan status
        scan.status = "completed"
        scan.completed_at = datetime.now().isoformat()
        await self.storage.update_scan(scan)

        self.running = False
        self.logger.info(f"Scan {scan_id} completed")

        # Notify callback
        if self.callback:
            self.callback('scan_completed', {'scan_id': scan_id})

    async def _run_module(
        self,
        module: IIntelligenceModule,
        target: str,
        scan_id: int
    ):
        """
        Run a single module

        Args:
            module: Module to execute
            target: Target to scan
            scan_id: Database ID of the scan
        """
        self.logger.info(f"Starting module: {module.name}")

        try:
            # Update module status
            module.progress.status = ModuleStatus.RUNNING
            module.progress.started_at = datetime.now().isoformat()

            # Notify callback
            if self.callback:
                self.callback('module_started', {
                    'module': module.name,
                    'progress': module.progress
                })

            findings_count = 0

            # Execute module and process findings
            async for finding in module.run(target, self._finding_callback):
                # Apply rate limiting
                await self.rate_limiter.acquire(module.name)

                # Add scan_id to finding
                finding.scan_id = scan_id

                # Store finding in database
                finding_id = await self.storage.add_finding(finding)
                finding.id = finding_id

                findings_count += 1
                module.progress.findings_count = findings_count

                # Notify callback with new finding
                if self.callback:
                    self.callback('finding_added', {
                        'module': module.name,
                        'finding': finding,
                        'progress': module.progress
                    })

            # Module completed successfully
            module.progress.status = ModuleStatus.COMPLETED
            module.progress.completed_at = datetime.now().isoformat()

            self.logger.info(f"Module {module.name} completed with {findings_count} findings")

        except Exception as e:
            # Module encountered an error
            module.progress.status = ModuleStatus.ERROR
            module.progress.message = str(e)
            module.progress.errors_count += 1
            self.logger.error(f"Module {module.name} error: {e}")

        finally:
            # Notify callback of completion
            if self.callback:
                self.callback('module_completed', {
                    'module': module.name,
                    'progress': module.progress
                })

            # Remove from active tasks
            if module.name in self.active_tasks:
                del self.active_tasks[module.name]

    def _finding_callback(self, finding: Finding):
        """Internal callback for module findings"""
        # This is called by modules for real-time updates
        # Can be used for additional processing
        pass

    async def stop_module(self, module_name: str):
        """Stop a running module"""
        if module_name in self.modules:
            module = self.modules[module_name]
            module.stop()
            self.logger.info(f"Stopped module: {module_name}")

            # Cancel task if running
            if module_name in self.active_tasks:
                task = self.active_tasks[module_name]
                task.cancel()

    async def stop_all(self):
        """Stop all running modules"""
        self.running = False
        for module_name in list(self.active_tasks.keys()):
            await self.stop_module(module_name)

    def get_module_status(self, module_name: str) -> Optional[ModuleStatus]:
        """Get status of a specific module"""
        if module_name in self.modules:
            return self.modules[module_name].get_status()
        return None

    def get_module_progress(self, module_name: str) -> Optional[Any]:
        """Get progress of a specific module"""
        if module_name in self.modules:
            return self.modules[module_name].get_progress()
        return None

    def get_active_modules(self) -> List[str]:
        """Get list of currently active modules"""
        return list(self.active_tasks.keys())

    def get_all_modules(self) -> List[str]:
        """Get list of all registered modules"""
        return list(self.modules.keys())

    def get_module_info(self, module_name: str) -> Optional[Dict[str, Any]]:
        """Get information about a module"""
        if module_name in self.modules:
            module = self.modules[module_name]
            return {
                'name': module.name,
                'description': module.description,
                'category': module.category,
                'status': module.get_status().value,
                'progress': module.get_progress()
            }
        return None
