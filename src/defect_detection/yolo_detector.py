"""YOLO-based defect detection"""

import cv2
import numpy as np
from typing import List, Dict, Union, Optional
from pathlib import Path
from ultralytics import YOLO
from ..utils.logger import logger
from ..utils.image_utils import load_image, draw_bounding_boxes, save_image


class YOLODefectDetector:
    """
Defect Detection using YOLO

Implements defect detection using YOLO11 architecture for:
- Crack detection
- Spalling detection  
- Corrosion detection
- Water damage detection

YOLO11 is the latest iteration with enhanced feature extraction,
optimized efficiency, and greater accuracy with fewer parameters.
"""
    
    def __init__(
        self,
        model_path: Optional[str] = None,
        confidence_threshold: float = 0.5,
        iou_threshold: float = 0.45
    ):
        """
        Initialize YOLO defect detector
        
        Args:
            model_path: Path to trained YOLO model (None for default)
            confidence_threshold: Minimum confidence for detection
            iou_threshold: IoU threshold for NMS
        """
        logger.info("Initializing YOLO Defect Detector")
        
        self.confidence_threshold = confidence_threshold
        self.iou_threshold = iou_threshold
        
        # Load model
        if model_path and Path(model_path).exists():
            logger.info(f"Loading custom model from {model_path}")
            self.model = YOLO(model_path)
        else:
            # Load default pretrained model for detection
            # NOTE: This needs to be trained on construction defects
            logger.info("Loading default YOLO11 model (will need training for defects)")
            self.model = YOLO("yolo11n.pt")  # Nano model for speed
        
        # Defect class names (customize based on your trained model)
        self.defect_classes = [
            "crack",
            "spalling",
            "corrosion",
            "water_damage",
            "deformation",
            "exposed_rebar",
            "scaling",
            "efflorescence"
        ]
        
        logger.info("YOLO Defect Detector initialized")
    
    def detect(
        self,
        image: Union[str, Path, np.ndarray],
        return_annotated: bool = True
    ) -> Dict:
        """
        Detect defects in image
        
        Args:
            image: Input image (path or numpy array)
            return_annotated: Whether to return annotated image
            
        Returns:
            Dictionary with detection results
        """
        # Load image if path is provided
        if isinstance(image, (str, Path)):
            image_array = load_image(image)
            image_path = str(image)
        else:
            image_array = image
            image_path = "array"
        
        logger.info(f"Running defect detection on {image_path}")
        
        # Run inference
        results = self.model.predict(
            image_array,
            conf=self.confidence_threshold,
            iou=self.iou_threshold,
            verbose=False
        )
        
        # Parse results
        detections = []
        result = results[0]
        
        if result.boxes is not None and len(result.boxes) > 0:
            boxes = result.boxes.xyxy.cpu().numpy()
            confidences = result.boxes.conf.cpu().numpy()
            class_ids = result.boxes.cls.cpu().numpy().astype(int)
            
            for box, conf, cls_id in zip(boxes, confidences, class_ids):
                # Get class name
                if cls_id < len(self.defect_classes):
                    class_name = self.defect_classes[cls_id]
                else:
                    class_name = f"class_{cls_id}"
                
                detections.append({
                    "class": class_name,
                    "confidence": float(conf),
                    "bbox": box.tolist(),
                    "severity": self._assess_severity(class_name, conf)
                })
        
        logger.info(f"Detected {len(detections)} defects")
        
        result_dict = {
            "image_path": image_path,
            "detections": detections,
            "detection_count": len(detections),
            "summary": self._generate_summary(detections)
        }
        
        # Add annotated image if requested
        if return_annotated and len(detections) > 0:
            annotated = self._draw_detections(image_array, detections)
            result_dict["annotated_image"] = annotated
        
        return result_dict
    
    def _assess_severity(self, defect_class: str, confidence: float) -> str:
        """
        Assess defect severity based on class and confidence
        
        Args:
            defect_class: Type of defect
            confidence: Detection confidence
            
        Returns:
            Severity level (low, medium, high, critical)
        """
        # Define severity mapping
        critical_defects = ["exposed_rebar", "spalling", "deformation"]
        high_defects = ["corrosion", "crack"]
        
        if defect_class in critical_defects:
            return "critical"
        elif defect_class in high_defects and confidence > 0.7:
            return "high"
        elif confidence > 0.65:
            return "medium"
        else:
            return "low"
    
    def _generate_summary(self, detections: List[Dict]) -> Dict:
        """Generate summary of detections"""
        summary = {
            "total_defects": len(detections),
            "by_type": {},
            "by_severity": {
                "critical": 0,
                "high": 0,
                "medium": 0,
                "low": 0
            }
        }
        
        for det in detections:
            # Count by type
            defect_type = det["class"]
            summary["by_type"][defect_type] = summary["by_type"].get(defect_type, 0) + 1
            
            # Count by severity
            severity = det["severity"]
            summary["by_severity"][severity] += 1
        
        return summary
    
    def _draw_detections(
        self,
        image: np.ndarray,
        detections: List[Dict]
    ) -> np.ndarray:
        """Draw detection boxes on image"""
        # Define colors for severity levels
        severity_colors = {
            "critical": (0, 0, 255),    # Red
            "high": (0, 165, 255),      # Orange
            "medium": (0, 255, 255),    # Yellow
            "low": (0, 255, 0)          # Green
        }
        
        result = image.copy()
        
        for det in detections:
            bbox = det["bbox"]
            severity = det["severity"]
            color = severity_colors.get(severity, (255, 255, 255))
            
            # Draw box
            x1, y1, x2, y2 = map(int, bbox)
            cv2.rectangle(result, (x1, y1), (x2, y2), color, 2)
            
            # Draw label
            label = f"{det['class']} {det['confidence']:.2f}"
            (text_w, text_h), _ = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1
            )
            cv2.rectangle(
                result,
                (x1, y1 - text_h - 10),
                (x1 + text_w, y1),
                color,
                -1
            )
            cv2.putText(
                result,
                label,
                (x1, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1
            )
        
        return result
    
    def detect_batch(
        self,
        image_paths: List[Union[str, Path]],
        save_results: bool = False,
        output_dir: Optional[Path] = None
    ) -> List[Dict]:
        """
        Detect defects in multiple images
        
        Args:
            image_paths: List of image paths
            save_results: Whether to save annotated images
            output_dir: Output directory for saved images
            
        Returns:
            List of detection results
        """
        results = []
        
        for i, image_path in enumerate(image_paths):
            logger.info(f"Processing image {i+1}/{len(image_paths)}")
            
            try:
                result = self.detect(image_path)
                results.append(result)
                
                # Save annotated image if requested
                if save_results and "annotated_image" in result and output_dir:
                    output_path = output_dir / f"annotated_{Path(image_path).name}"
                    save_image(result["annotated_image"], output_path)
                    logger.info(f"Saved annotated image to {output_path}")
                    
            except Exception as e:
                logger.error(f"Failed to process {image_path}: {e}")
                results.append({
                    "image_path": str(image_path),
                    "error": str(e)
                })
        
        return results
    
    def train(
        self,
        data_yaml: str,
        epochs: int = 100,
        imgsz: int = 640,
        batch: int = 16
    ):
        """
        Train the YOLO model on custom defect dataset
        
        Args:
            data_yaml: Path to dataset YAML configuration
            epochs: Number of training epochs
            imgsz: Image size
            batch: Batch size
        """
        logger.info(f"Starting training with {data_yaml}")
        
        self.model.train(
            data=data_yaml,
            epochs=epochs,
            imgsz=imgsz,
            batch=batch,
            project="defect_detection",
            name="train"
        )
        
        logger.info("Training complete")
