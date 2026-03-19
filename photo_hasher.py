"""
AI Duplicate Photo Cleaner - Photo Hashing Module
Uses perceptual hashing to detect visually similar images
"""

import os
import hashlib
from PIL import Image
import imagehash
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class PhotoHash:
    """Represents a photo with its perceptual hash"""
    path: str
    phash: str
    dhash: str
    ahash: str
    whash: str
    file_hash: str
    size: int
    dimensions: Tuple[int, int]


class PhotoHasher:
    """
    AI-powered photo hashing using multiple perceptual hash algorithms
    """
    
    def __init__(self, hash_size: int = 8):
        self.hash_size = hash_size
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp', '.tiff'}
    
    def calculate_hashes(self, image_path: str) -> Optional[PhotoHash]:
        """
        Calculate multiple perceptual hashes for an image
        
        Args:
            image_path: Path to the image file
            
        Returns:
            PhotoHash object or None if failed
        """
        try:
            with Image.open(image_path) as img:
                # Convert to RGB if necessary
                if img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')
                
                # Calculate perceptual hashes
                phash = str(imagehash.phash(img, hash_size=self.hash_size))
                dhash = str(imagehash.dhash(img, hash_size=self.hash_size))
                ahash = str(imagehash.average_hash(img, hash_size=self.hash_size))
                whash = str(imagehash.whash(img, hash_size=self.hash_size))
                
                # Calculate file hash
                file_hash = self._calculate_file_hash(image_path)
                
                # Get file info
                size = os.path.getsize(image_path)
                dimensions = img.size
                
                return PhotoHash(
                    path=image_path,
                    phash=phash,
                    dhash=dhash,
                    ahash=ahash,
                    whash=whash,
                    file_hash=file_hash,
                    size=size,
                    dimensions=dimensions
                )
        except Exception as e:
            logger.error(f"Error processing {image_path}: {e}")
            return None
    
    def _calculate_file_hash(self, file_path: str) -> str:
        """Calculate MD5 hash of file content"""
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def scan_directory(self, directory: str, recursive: bool = True) -> List[PhotoHash]:
        """
        Scan directory for images and calculate their hashes
        
        Args:
            directory: Root directory to scan
            recursive: Whether to scan subdirectories
            
        Returns:
            List of PhotoHash objects
        """
        photo_hashes = []
        directory = Path(directory)
        
        pattern = "**/*" if recursive else "*"
        
        for file_path in directory.glob(pattern):
            if file_path.suffix.lower() in self.supported_formats:
                logger.info(f"Processing: {file_path}")
                photo_hash = self.calculate_hashes(str(file_path))
                if photo_hash:
                    photo_hashes.append(photo_hash)
        
        logger.info(f"Scanned {len(photo_hashes)} images")
        return photo_hashes
    
    def hash_distance(self, hash1: str, hash2: str) -> int:
        """Calculate Hamming distance between two hex hashes"""
        if len(hash1) != len(hash2):
            return float('inf')
        
        # Convert hex to binary and count differences
        int1 = int(hash1, 16)
        int2 = int(hash2, 16)
        xor = int1 ^ int2
        return bin(xor).count('1')
    
    def is_similar(self, photo1: PhotoHash, photo2: PhotoHash, 
                   phash_threshold: int = 10, 
                   dhash_threshold: int = 10,
                   ahash_threshold: int = 10) -> bool:
        """
        Determine if two photos are similar based on multiple hash comparisons
        
        Args:
            photo1: First photo hash
            photo2: Second photo hash
            phash_threshold: Maximum Hamming distance for phash
            dhash_threshold: Maximum Hamming distance for dhash
            ahash_threshold: Maximum Hamming distance for ahash
            
        Returns:
            True if photos are similar
        """
        # Check exact file hash first (exact duplicates)
        if photo1.file_hash == photo2.file_hash:
            return True
        
        # Check perceptual hashes
        phash_dist = self.hash_distance(photo1.phash, photo2.phash)
        dhash_dist = self.hash_distance(photo1.dhash, photo2.dhash)
        ahash_dist = self.hash_distance(photo1.ahash, photo2.ahash)
        
        # Weighted similarity score
        # pHash is most reliable, followed by dHash, then aHash
        similarity_score = (
            (phash_dist <= phash_threshold) * 0.5 +
            (dhash_dist <= dhash_threshold) * 0.3 +
            (ahash_dist <= ahash_threshold) * 0.2
        )
        
        return similarity_score >= 0.5


if __name__ == "__main__":
    # Test the hasher
    hasher = PhotoHasher()
    print("Photo Hasher initialized successfully")
    print(f"Supported formats: {hasher.supported_formats}")
