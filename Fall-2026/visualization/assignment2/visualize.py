# Note: Portions of this code (particularly the MotionDetetor class) were adapted from
# https://reintech.io/blog/motion-detection-tracking-system-opencv

import cv2 as cv
import argparse

class MotionDetector:
    def __init__(self, history=150, var_threshold=16, detect_shadows=False):
        """Initialize background subtractor and parameters for motion detection."""

        self.back_sub = cv.createBackgroundSubtractorMOG2(
            history=history,
            varThreshold=var_threshold,
            detectShadows=detect_shadows
        )
        self.min_contour_area = 250

    def detect(self, frame):
        """Detect motion by generating foreground mask"""
        
        fgmask = self.back_sub.apply(frame)
        
        if self.back_sub.getDetectShadows():
            fgmask[fgmask == 127] = 0
            
        return fgmask

    def get_motion_contours(self, fgmask):
        """Generate contours for the detected motion in the foreground mask"""

        kernel = cv.getStructuringElement(cv.MORPH_ELLIPSE, (4, 4))
        fgmask = cv.morphologyEx(fgmask, cv.MORPH_OPEN, kernel)
        clean_mask = cv.morphologyEx(fgmask, cv.MORPH_OPEN, kernel)
        clean_mask = cv.dilate(clean_mask, kernel, iterations=2)

        contours, _ = cv.findContours(
            clean_mask, 
            cv.RETR_EXTERNAL, 
            cv.CHAIN_APPROX_SIMPLE
        )
        
        return [c for c in contours if cv.contourArea(c) > self.min_contour_area]


def visualize(source, destination):

    # Initialize motion detector and video capture using source file
    detector = MotionDetector(history=500, var_threshold=16)
    cap = cv.VideoCapture(source)

    # Start reading in frames and initialize video writer for output
    ret, frame = cap.read()
    fps = cap.get(cv.CAP_PROP_FPS)
    height, width = frame.shape[:2]
    writer = cv.VideoWriter(
        destination, cv.VideoWriter_fourcc(*"mp4v"), fps, (width, height)
    )

    # Control message in terminal
    print("Press 'q' to quit, 'p' to pause/resume.")

    # Begin frame processing loop
    while True:

        if not ret:
            break
        
        # Detect motion and generate contours for the current frame
        fgmask = detector.detect(frame)
        contours = detector.get_motion_contours(fgmask)

        # Dim everything not within a countour
        result = cv.convertScaleAbs(frame, alpha=0.25)
        
        # Generate motion bounding boxes, removing excess noise and unreasonably small/large countours
        if len(contours) < 6:
            for contour in contours:
                if cv.contourArea(contour) > 100000 or cv.contourArea(contour) < 250:
                    continue
                x, y, w, h = cv.boundingRect(contour)
                result[y:y+h, x:x+w] = frame[y:y+h, x:x+w]
                cv.rectangle(result, (x, y), (x+w, y+h), (0, 255, 0), 2)

        # Write frame to output video
        writer.write(result)

        # Display visualization
        cv.imshow('Original Footage', frame)
        cv.imshow('Motion Visualization', result)

        # Enable user input for quitting, pausing/resuming, and fast-forwarding
        key = cv.waitKey(20)
        if key == ord('q'):
            print("Exiting...")
            break
        elif key == ord('p'):
            print("Paused. Press 'p' to continue.")
            while True:
                if cv.waitKey(5) == ord('p'):
                    print("Resuming...")
                    break
                elif cv.waitKey(5) == ord('q'):
                    print("Exiting...")
                    cap.release()
                    cv.destroyAllWindows()
                    return
        elif key == ord('f'):
            print("Fast forwarding 5 seconds...")
            cap.set(cv.CAP_PROP_POS_MSEC, cap.get(cv.CAP_PROP_POS_MSEC) + 5000)
            ret, frame = cap.read()
            continue

        # Read next frame
        ret, frame = cap.read()

    # Release resources
    cap.release()
    cv.destroyAllWindows()


if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("destination")
    args = parser.parse_args()

    visualize(args.source, args.destination)