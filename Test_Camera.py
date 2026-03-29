import cv2
import datetime

# Open webcam
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Error: Cannot open camera")
    exit()

while True:
    ret, frame = cap.read()
    
    if not ret:
        print("Failed to grab frame")
        break

    # Show the frame
    cv2.imshow("Webcam", frame)

    # Wait for key press
    key = cv2.waitKey(1) & 0xFF

    if key == ord('q'):
        # Quit the loop
        break
    elif key == ord(' '):
        # Capture and save the image when SPACEBAR is pressed
        # Use timestamp to avoid overwriting files
        filename = f"capture_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        cv2.imwrite(filename, frame)
        print(f"Image saved as {filename}")

# Release resources
cap.release()
cv2.destroyAllWindows()
