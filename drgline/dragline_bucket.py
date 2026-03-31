import random

# Safe limits
MAX_BUCKET_HEIGHT = 12     # meters
MAX_SWING_ANGLE = 60       # degrees

def get_bucket_data():
    bucket_height = round(random.uniform(0, 15), 2)
    swing_angle = round(random.uniform(-90, 90), 2)

    if bucket_height > MAX_BUCKET_HEIGHT:
        status = "DANGER"
        color = "red"
    elif abs(swing_angle) > MAX_SWING_ANGLE:
        status = "WARNING"
        color = "orange"
    else:
        status = "SAFE"
        color = "green"

    return bucket_height, swing_angle, status, color