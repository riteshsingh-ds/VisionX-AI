# Privacy & Data Retention (VisionX AI)
- Process only cameras and media you are authorized to use. VisionX AI has no covert-capture features.
- No facial recognition or identity inference is implemented.
- Live frames are processed in memory and discarded; video is not recorded by default.
- Uploaded videos are deleted as soon as processing ends. Annotated outputs and detection records (labels, boxes, confidences) persist until deleted by retention cleanup.
- Retention is set by an admin (Admin > Data retention; 0 = keep forever) and is applied when "Run cleanup now" is pressed (no scheduler yet).
- Camera URLs/credentials are encrypted at rest (Fernet, key from CAMERA_KEY or JWT_SECRET) and never returned by the API. Changing the key makes stored camera URLs unreadable.
