"""
WD14 Tagger integration for automatic image tagging.
Tags images with descriptive labels for training data preparation.
"""

import os
import logging
from pathlib import Path
from typing import List, Dict, Optional
import subprocess

logger = logging.getLogger(__name__)


class WD14Tagger:
    """
    WD14 Tagger wrapper for automatic image tagging.
    Generates .txt files with tags for each image.
    """
    
    def __init__(self, model_path: Optional[str] = None, threshold: float = 0.35):
        """
        Initialize WD14 Tagger.
        
        Args:
            model_path: Path to WD14 model directory (auto-download if None)
            threshold: Confidence threshold for tags (0-1)
        """
        self.model_path = model_path
        self.threshold = threshold
        logger.info(f"Initialized WD14Tagger with threshold: {threshold}")
    
    def tag_image(self, image_path: str, output_path: Optional[str] = None, trigger_word: Optional[str] = None) -> str:
        """
        Tag a single image and generate .txt file.
        
        Args:
            image_path: Path to input image
            output_path: Optional output .txt path (default: same as image with .txt extension)
            
        Returns:
            Path to generated .txt file
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")
        
        if output_path is None:
            output_path = str(Path(image_path).with_suffix('.txt'))
        
        try:
            # Try to use wd14-tagger CLI if available
            result = self._tag_with_cli(image_path, output_path)
            if result:
                return output_path
        except Exception as e:
            logger.warning(f"CLI tagging failed: {e}, trying Python API")
        
        # Fallback to Python API
        return self._tag_with_python(image_path, output_path)
    
    def _tag_with_cli(self, image_path: str, output_path: str) -> bool:
        """
        Tag image using wd14-tagger CLI.
        
        Args:
            image_path: Path to input image
            output_path: Path to output .txt file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Check if wd14-tagger is available
            result = subprocess.run(
                ["wd14-tagger", "--version"],
                capture_output=True,
                timeout=5
            )
            
            if result.returncode != 0:
                return False
            
            # Run tagging command
            cmd = [
                "wd14-tagger",
                "tag",
                image_path,
                "--threshold", str(self.threshold),
                "--output", output_path
            ]
            
            if self.model_path:
                cmd.extend(["--model", self.model_path])
            
            result = subprocess.run(cmd, capture_output=True, timeout=60)
            
            if result.returncode == 0:
                logger.info(f"Tagged image: {image_path} -> {output_path}")
                return True
            
            return False
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False
    
    def _tag_with_python(self, image_path: str, output_path: str) -> str:
        """
        Tag image using Python API (placeholder implementation).
        In production, this would use the wd14-tagger Python library.
        
        Args:
            image_path: Path to input image
            output_path: Path to output .txt file
            
        Returns:
            Path to generated .txt file
        """
        # Placeholder: Generate basic tags
        # In production, integrate with actual WD14 Tagger library
        logger.warning("Using placeholder tagging (install wd14-tagger for full functionality)")
        
        # Generate placeholder tags
        tags = ["1girl", "solo", "standing"]
        
        # Write tags to file
        tag_text = ', '.join(tags)
        if trigger_word and trigger_word not in tag_text:
            tag_text = f"{trigger_word}, {tag_text}"
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(tag_text)
        
        logger.info(f"Generated placeholder tags: {output_path}")
        return output_path
    
    def tag_directory(self, directory: str, trigger_word: Optional[str] = None) -> List[str]:
        """
        Tag all images in a directory.
        
        Args:
            directory: Directory containing images
            trigger_word: Optional trigger word to prepend to tags
            
        Returns:
            List of generated .txt file paths
        """
        image_extensions = {'.jpg', '.jpeg', '.png', '.webp', '.bmp'}
        image_files = [
            f for f in os.listdir(directory)
            if Path(f).suffix.lower() in image_extensions
        ]
        
        txt_files = []
        for image_file in image_files:
            image_path = os.path.join(directory, image_file)
            txt_path = self.tag_image(image_path)
            
            # Prepend trigger word if provided
            if trigger_word:
                self._prepend_trigger_word(txt_path, trigger_word)
            
            txt_files.append(txt_path)
        
        logger.info(f"Tagged {len(txt_files)} images in {directory}")
        return txt_files
    
    def _prepend_trigger_word(self, txt_path: str, trigger_word: str) -> None:
        """
        Prepend trigger word to tags file.
        
        Args:
            txt_path: Path to .txt file
            trigger_word: Trigger word to prepend
        """
        try:
            with open(txt_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            
            # Prepend trigger word if not already present
            if trigger_word not in content:
                new_content = f"{trigger_word}, {content}"
            else:
                new_content = content
            
            with open(txt_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
        except Exception as e:
            logger.error(f"Error prepending trigger word to {txt_path}: {e}")
