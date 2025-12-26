"""
Image generation interface abstraction.
Provides extensible interface for different image generation providers.
"""

from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
from pathlib import Path
import logging
import requests
import base64
import tempfile
import os

logger = logging.getLogger(__name__)


class ImageGenerator(ABC):
    """
    Abstract base class for image generation providers.
    All image generation providers must implement this interface.
    """
    
    @abstractmethod
    def generate(
        self,
        prompt: str,
        ref_image_path: Optional[str] = None,
        negative_prompt: Optional[str] = None,
        width: int = 512,
        height: int = 768,
        seed: Optional[int] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate an image from a prompt.
        
        Args:
            prompt: Text prompt for image generation
            ref_image_path: Optional path to reference image
            negative_prompt: Optional negative prompt
            width: Image width in pixels
            height: Image height in pixels
            seed: Optional random seed for reproducibility
            **kwargs: Additional provider-specific parameters
            
        Returns:
            Dictionary containing:
                - image_path: Path to generated image file
                - seed: Seed used for generation
                - metadata: Additional generation metadata
        """
        pass
    
    @abstractmethod
    def generate_batch(
        self,
        prompts: List[str],
        ref_image_path: Optional[str] = None,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Generate multiple images in batch.
        
        Args:
            prompts: List of text prompts
            ref_image_path: Optional path to reference image
            **kwargs: Additional parameters
            
        Returns:
            List of generation result dictionaries
        """
        pass


class NanoBananaGenerator(ImageGenerator):
    """
    Nano Banana image generation provider implementation.
    Connects to Nano Banana API for image generation.
    """
    
    def __init__(self, api_url: str = "http://localhost:7860", timeout: int = 300):
        """
        Initialize Nano Banana generator.
        
        Args:
            api_url: Nano Banana API endpoint URL
            timeout: Request timeout in seconds
        """
        self.api_url = api_url.rstrip('/')
        self.timeout = timeout
        logger.info(f"Initialized NanoBananaGenerator with API URL: {self.api_url}")
    
    def generate(
        self,
        prompt: str,
        ref_image_path: Optional[str] = None,
        negative_prompt: Optional[str] = None,
        width: int = 512,
        height: int = 768,
        seed: Optional[int] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate image using Nano Banana API.
        
        Args:
            prompt: Text prompt for image generation
            ref_image_path: Optional path to reference image
            negative_prompt: Optional negative prompt
            width: Image width in pixels
            height: Image height in pixels
            seed: Optional random seed
            **kwargs: Additional parameters
            
        Returns:
            Dictionary with image_path, seed, and metadata
        """
        try:
            # Prepare API request payload
            payload = {
                "prompt": prompt,
                "negative_prompt": negative_prompt or "",
                "width": width,
                "height": height,
                "steps": kwargs.get("steps", 20),
                "cfg_scale": kwargs.get("cfg_scale", 7.0),
            }
            
            if seed is not None:
                payload["seed"] = seed
            
            # Handle reference image if provided
            files = None
            if ref_image_path and os.path.exists(ref_image_path):
                with open(ref_image_path, 'rb') as f:
                    files = {"image": f}
            
            # Make API request
            response = requests.post(
                f"{self.api_url}/api/v1/generate",
                json=payload,
                files=files,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            result = response.json()
            
            # Save generated image to temporary file
            if "image" in result:
                image_data = base64.b64decode(result["image"])
                output_dir = Path(tempfile.gettempdir()) / "mgen_generated"
                output_dir.mkdir(exist_ok=True)
                
                output_path = output_dir / f"generated_{seed or 'auto'}.png"
                with open(output_path, 'wb') as f:
                    f.write(image_data)
                
                logger.info(f"Generated image saved to: {output_path}")
                
                return {
                    "image_path": str(output_path),
                    "seed": result.get("seed", seed),
                    "metadata": result.get("metadata", {})
                }
            else:
                raise ValueError("No image data in API response")
                
        except Exception as e:
            logger.error(f"Error generating image with Nano Banana: {e}")
            raise
    
    def generate_batch(
        self,
        prompts: List[str],
        ref_image_path: Optional[str] = None,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Generate multiple images in batch.
        
        Args:
            prompts: List of text prompts
            ref_image_path: Optional path to reference image
            **kwargs: Additional parameters
            
        Returns:
            List of generation result dictionaries
        """
        results = []
        for i, prompt in enumerate(prompts):
            logger.info(f"Generating image {i+1}/{len(prompts)}")
            result = self.generate(prompt, ref_image_path=ref_image_path, **kwargs)
            results.append(result)
        return results


class MidjourneyGenerator(ImageGenerator):
    """
    Midjourney image generation provider (placeholder for future implementation).
    """
    
    def __init__(self, api_key: str):
        """
        Initialize Midjourney generator.
        
        Args:
            api_key: Midjourney API key
        """
        self.api_key = api_key
        logger.warning("MidjourneyGenerator is not yet implemented")
    
    def generate(self, prompt: str, ref_image_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """Placeholder implementation."""
        raise NotImplementedError("Midjourney integration not yet implemented")
    
    def generate_batch(self, prompts: List[str], ref_image_path: Optional[str] = None, **kwargs) -> List[Dict[str, Any]]:
        """Placeholder implementation."""
        raise NotImplementedError("Midjourney integration not yet implemented")


class DALLEGenerator(ImageGenerator):
    """
    DALL-E image generation provider (placeholder for future implementation).
    """
    
    def __init__(self, api_key: str):
        """
        Initialize DALL-E generator.
        
        Args:
            api_key: OpenAI API key
        """
        self.api_key = api_key
        logger.warning("DALLEGenerator is not yet implemented")
    
    def generate(self, prompt: str, ref_image_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """Placeholder implementation."""
        raise NotImplementedError("DALL-E integration not yet implemented")
    
    def generate_batch(self, prompts: List[str], ref_image_path: Optional[str] = None, **kwargs) -> List[Dict[str, Any]]:
        """Placeholder implementation."""
        raise NotImplementedError("DALL-E integration not yet implemented")


def create_image_generator(provider: str, **kwargs) -> ImageGenerator:
    """
    Factory function to create appropriate image generator instance.
    
    Args:
        provider: Provider name ('nanobanana', 'midjourney', 'dalle')
        **kwargs: Provider-specific configuration
        
    Returns:
        ImageGenerator instance
        
    Raises:
        ValueError: If provider is not supported
    """
    if provider == "nanobanana":
        return NanoBananaGenerator(**kwargs)
    elif provider == "midjourney":
        return MidjourneyGenerator(**kwargs)
    elif provider == "dalle":
        return DALLEGenerator(**kwargs)
    else:
        raise ValueError(f"Unsupported image generation provider: {provider}")
