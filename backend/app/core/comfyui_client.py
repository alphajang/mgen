"""
ComfyUI API client for batch image generation.
Handles workflow execution, progress monitoring, and result retrieval.
"""

import json
import logging
import requests
try:
    import websocket
except ImportError:
    websocket = None  # websocket-client package not installed
import threading
import time
from pathlib import Path
from typing import Dict, Any, List, Optional, Callable
import uuid

logger = logging.getLogger(__name__)


class ComfyUIClient:
    """
    Client for interacting with ComfyUI API.
    Manages workflow execution and real-time progress updates.
    """
    
    def __init__(self, api_url: str = "http://localhost:8188"):
        """
        Initialize ComfyUI client.
        
        Args:
            api_url: ComfyUI API base URL
        """
        self.api_url = api_url.rstrip('/')
        self.ws_url = self.api_url.replace('http://', 'ws://').replace('https://', 'wss://')
        self.client_id = str(uuid.uuid4())
        logger.info(f"Initialized ComfyUIClient with API URL: {self.api_url}")
    
    def check_connection(self) -> bool:
        """
        Check if ComfyUI server is accessible.
        
        Returns:
            True if server is online, False otherwise
        """
        try:
            response = requests.get(f"{self.api_url}/system_stats", timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.warning(f"ComfyUI connection check failed: {e}")
            return False
    
    def load_workflow_template(self, template_path: str) -> Dict[str, Any]:
        """
        Load workflow JSON template from file.
        
        Args:
            template_path: Path to workflow JSON file
            
        Returns:
            Workflow dictionary
        """
        with open(template_path, 'r', encoding='utf-8') as f:
            workflow = json.load(f)
        logger.info(f"Loaded workflow template: {template_path}")
        return workflow
    
    def update_workflow_prompt(
        self,
        workflow: Dict[str, Any],
        prompt: str,
        negative_prompt: str = "",
        seed: Optional[int] = None,
        control_image_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Update workflow with new prompt and parameters.
        
        Args:
            workflow: Workflow dictionary
            prompt: Positive prompt
            negative_prompt: Negative prompt
            seed: Random seed
            control_image_path: Optional path to control image
            
        Returns:
            Updated workflow dictionary
        """
        # Find KSampler node (usually node "3" or similar)
        # This is a simplified implementation - adjust based on your workflow structure
        workflow_copy = json.loads(json.dumps(workflow))  # Deep copy
        
        # Update prompt in workflow
        # Note: Actual node IDs depend on your workflow structure
        for node_id, node_data in workflow_copy.get("prompt", {}).items():
            if isinstance(node_data, dict):
                # Update positive prompt
                if "inputs" in node_data:
                    if "text" in node_data["inputs"]:
                        node_data["inputs"]["text"] = prompt
                    if "text_g" in node_data["inputs"]:
                        node_data["inputs"]["text_g"] = prompt
                
                # Update negative prompt
                if "inputs" in node_data:
                    if "text_l" in node_data["inputs"]:
                        node_data["inputs"]["text_l"] = negative_prompt
                
                # Update seed if provided
                if seed is not None and "seed" in node_data.get("inputs", {}):
                    node_data["inputs"]["seed"] = seed
        
        # Handle control image if provided
        if control_image_path:
            self._inject_control_image(workflow_copy, control_image_path)
        else:
            self._disable_controlnet(workflow_copy)
        
        return workflow_copy
    
    def _inject_control_image(self, workflow: Dict[str, Any], image_path: str) -> None:
        """
        Inject control image into workflow.
        
        Args:
            workflow: Workflow dictionary
            image_path: Path to control image
        """
        # Upload image first
        image_name = self.upload_image(image_path)
        
        # Find ControlNet node and update
        # This is workflow-specific - adjust based on your structure
        for node_id, node_data in workflow.get("prompt", {}).items():
            if isinstance(node_data, dict) and "class_type" in node_data:
                if "ControlNet" in node_data["class_type"]:
                    node_data["inputs"]["image"] = image_name
                    node_data["inputs"]["strength"] = 1.0
    
    def _disable_controlnet(self, workflow: Dict[str, Any]) -> None:
        """
        Disable ControlNet in workflow by setting strength to 0.
        
        Args:
            workflow: Workflow dictionary
        """
        for node_id, node_data in workflow.get("prompt", {}).items():
            if isinstance(node_data, dict) and "class_type" in node_data:
                if "ControlNet" in node_data["class_type"]:
                    node_data["inputs"]["strength"] = 0.0
    
    def upload_image(self, image_path: str) -> str:
        """
        Upload image to ComfyUI server.
        
        Args:
            image_path: Path to local image file
            
        Returns:
            Filename on server
        """
        filename = Path(image_path).name
        
        with open(image_path, 'rb') as f:
            files = {"image": (filename, f, "image/png")}
            data = {"overwrite": "true"}
            
            response = requests.post(
                f"{self.api_url}/upload/image",
                files=files,
                data=data,
                timeout=30
            )
            response.raise_for_status()
        
        logger.info(f"Uploaded image: {filename}")
        return filename
    
    def queue_prompt(self, workflow: Dict[str, Any]) -> str:
        """
        Queue a workflow for execution.
        
        Args:
            workflow: Workflow dictionary
            
        Returns:
            Prompt ID for tracking
        """
        payload = {
            "prompt": workflow.get("prompt", workflow),
            "client_id": self.client_id
        }
        
        response = requests.post(
            f"{self.api_url}/prompt",
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        
        result = response.json()
        prompt_id = result.get("prompt_id")
        logger.info(f"Queued prompt: {prompt_id}")
        return prompt_id
    
    def get_image(self, filename: str, subfolder: str = "", folder_type: str = "output") -> bytes:
        """
        Download generated image from ComfyUI.
        
        Args:
            filename: Image filename
            subfolder: Subfolder path
            folder_type: Folder type (output, input, temp)
            
        Returns:
            Image bytes
        """
        data = {
            "filename": filename,
            "subfolder": subfolder,
            "type": folder_type
        }
        
        response = requests.get(
            f"{self.api_url}/view",
            params=data,
            timeout=30
        )
        response.raise_for_status()
        
        return response.content
    
    def listen_for_progress(
        self,
        on_progress: Optional[Callable[[Dict[str, Any]], None]] = None,
        on_complete: Optional[Callable[[str], None]] = None
    ) -> None:
        """
        Listen for WebSocket progress updates.
        
        Args:
            on_progress: Callback for progress updates (receives progress dict)
            on_complete: Callback for completion (receives image filename)
        """
        def on_message(ws, message):
            try:
                data = json.loads(message)
                
                if data.get("type") == "progress":
                    if on_progress:
                        on_progress(data)
                
                elif data.get("type") == "execution_cached":
                    logger.info("Execution cached")
                
                elif data.get("type") == "executing":
                    if data.get("data", {}).get("node") is None:
                        # Execution complete
                        if on_complete:
                            on_complete(data.get("data", {}).get("prompt_id", ""))
                
                elif data.get("type") == "executed":
                    # Image generated
                    output = data.get("data", {}).get("output", {})
                    if "images" in output:
                        for image_info in output["images"]:
                            filename = image_info.get("filename")
                            if filename and on_complete:
                                on_complete(filename)
            
            except Exception as e:
                logger.error(f"Error processing WebSocket message: {e}")
        
        def on_error(ws, error):
            logger.error(f"WebSocket error: {error}")
        
        def on_close(ws, close_status_code, close_msg):
            logger.info("WebSocket connection closed")
        
        if websocket is None:
            raise ImportError("websocket-client package is required for WebSocket functionality")
        
        ws_url = f"{self.ws_url}/ws?clientId={self.client_id}"
        ws = websocket.WebSocketApp(
            ws_url,
            on_message=on_message,
            on_error=on_error,
            on_close=on_close
        )
        
        ws.run_forever()
    
    def generate_batch(
        self,
        workflow_template: Dict[str, Any],
        prompts: List[Dict[str, Any]],
        output_dir: str,
        on_progress: Optional[Callable[[int, int], None]] = None
    ) -> List[str]:
        """
        Generate multiple images in batch.
        
        Args:
            workflow_template: Base workflow template
            prompts: List of prompt dictionaries with 'prompt', 'negative_prompt', 'seed', 'control_image'
            output_dir: Directory to save generated images
            on_progress: Optional progress callback (current, total)
            
        Returns:
            List of generated image paths
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        generated_images = []
        
        for i, prompt_data in enumerate(prompts):
            logger.info(f"Generating image {i+1}/{len(prompts)}")
            
            # Update workflow
            workflow = self.update_workflow_prompt(
                workflow_template,
                prompt=prompt_data.get("prompt", ""),
                negative_prompt=prompt_data.get("negative_prompt", ""),
                seed=prompt_data.get("seed"),
                control_image_path=prompt_data.get("control_image")
            )
            
            # Queue prompt
            prompt_id = self.queue_prompt(workflow)
            
            # Wait for completion (simplified - in production use WebSocket)
            time.sleep(5)  # Placeholder - should use proper async waiting
            
            # Download image (simplified - should get actual filename from WebSocket)
            # This is a placeholder implementation
            if on_progress:
                on_progress(i + 1, len(prompts))
        
        return generated_images
