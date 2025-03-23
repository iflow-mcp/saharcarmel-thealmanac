"""Background worker for processing tasks."""
import asyncio
import logging
from pathlib import Path
from typing import Optional

from almanac.crawler.adapter import DocumentationCrawler
from almanac.tasks.models import TaskStatus
from almanac.tasks.queue import TaskQueue
from almanac.tasks.store import TaskStore

logger = logging.getLogger(__name__)


class TaskWorker:
    """Worker for processing background tasks."""

    def __init__(
        self,
        queue: TaskQueue,
        store: TaskStore,
        docs_dir: Optional[Path] = None
    ):
        """Initialize the task worker.
        
        Args:
            queue: Task queue to process tasks from
            store: Task store for storing results
            docs_dir: Directory for documentation storage
        """
        self.queue = queue
        self.store = store
        self.docs_dir = docs_dir or Path("docs")
        self.crawler = DocumentationCrawler(docs_dir=str(self.docs_dir))
        self.running = False
        self._loop = None

    async def start(self):
        """Start the worker process."""
        self.running = True
        self._loop = asyncio.get_event_loop()
        logger.info("Starting task worker")
        try:
            await self._process_tasks()
        except asyncio.CancelledError:
            logger.info("Worker task cancelled")
        finally:
            await self.stop()

    async def stop(self):
        """Stop the worker process."""
        if self.running:
            self.running = False
            logger.info("Stopping task worker")
            if self._loop and self._loop.is_running():
                for task in asyncio.all_tasks(self._loop):
                    if task is not asyncio.current_task():
                        task.cancel()
                        try:
                            await task
                        except asyncio.CancelledError:
                            pass

    async def _process_tasks(self):
        """Main task processing loop."""
        while self.running:
            try:
                # Get next task
                task = await self.queue.get_next_task()
                if not task:
                    # No tasks, sleep and try again
                    await asyncio.sleep(1)
                    continue

                # Process task
                logger.info(f"Processing task {task.id} ({task.type})")
                await self.queue.update_task(
                    task_id=task.id,
                    status=TaskStatus.RUNNING,
                    progress=0,
                    message="Starting task"
                )

                try:
                    # Dispatch to appropriate handler
                    if task.type == "download_documentation":
                        await self._handle_download(task)
                    else:
                        raise ValueError(f"Unknown task type: {task.type}")

                except Exception as e:
                    logger.exception(f"Error processing task {task.id}")
                    await self.queue.update_task(
                        task_id=task.id,
                        status=TaskStatus.FAILED,
                        message=f"Error: {str(e)}"
                    )
                    # Store error result
                    await self.store.store_result(
                        task_id=task.id,
                        content="",
                        error=str(e)
                    )

            except Exception:
                logger.exception("Error in task processing loop")
                await asyncio.sleep(1)

    async def _handle_download(self, task):
        """Handle a documentation download task."""
        source_name = task.params.get("source_name")
        url = task.params.get("url")

        # Update status
        await self.queue.update_task(
            task_id=task.id,
            progress=10,
            message=f"Starting download for {source_name} from {url}"
        )

        # Add or update source
        existing_source = self.crawler.get_source(source_name)
        if existing_source:
            if existing_source.get("url") != url:
                self.crawler.remove_source(source_name)
                self.crawler.add_source(source_name, url)
        else:
            self.crawler.add_source(source_name, url)

        # Download documentation with progress updates
        try:
            # Start the download
            await self.queue.update_task(
                task_id=task.id,
                progress=20,
                message=f"Downloading documentation for {source_name}"
            )

            # Perform the actual download
            output_dir = await self.crawler.download_documentation(source_name)

            if not output_dir:
                raise Exception(
                    f"Failed to download documentation for {source_name}"
                )

            # Update status and store result
            await self.queue.update_task(
                task_id=task.id,
                status=TaskStatus.COMPLETED,
                progress=100,
                message=f"Download completed for {source_name}"
            )

            result = {
                "source_name": source_name,
                "url": url,
                "output_dir": str(output_dir)
            }

            result_id = await self.store.store_result(
                task_id=task.id,
                content=str(result)
            )

            # Update task with result ID
            await self.queue.update_task(
                task_id=task.id,
                result_id=result_id
            )

        except Exception:
            logger.exception(
                f"Error downloading documentation for {source_name}"
            )
            raise
