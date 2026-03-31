import tkinter as tk
import random

# ------------------------
# Safe Limits (Constants)
# ------------------------
MAX_BUCKET_HEIGHT = 12     # meters
MAX_SWING_ANGLE = 60       # degrees

# ------------------------
# Create Main Window
# ------------------------
root = tk.Tk()
root.title("Dragline Smart Guidance System")
root.geometry("400x300")

# ------------------------
# Labels
# ------------------------
height_label = tk.Label(root, text="Bucket Height: ", font=("Arial", 14))
height_label.pack(pady=10)

angle_label = tk.Label(root, text="Swing Angle: ", font=("Arial", 14))
angle_label.pack(pady=10)

status_label = tk.Label(root, text="Status: ", font=("Arial", 16, "bold"))
status_label.pack(pady=20)

# ------------------------
# Update Function
# ------------------------
def update_values():
    # Simulated sensor data
    bucket_height = round(random.uniform(0, 15), 2)
    swing_angle = round(random.uniform(-90, 90), 2)

    height_label.config(text=f"Bucket Height: {bucket_height} m")
    angle_label.config(text=f"Swing Angle: {swing_angle} °")

    # Safety Logic
    if bucket_height > MAX_BUCKET_HEIGHT:
        status_label.config(text="Status: DANGER ⚠", fg="red")
    elif abs(swing_angle) > MAX_SWING_ANGLE:
        status_label.config(text="Status: WARNING ⚠", fg="orange")
    else:
        status_label.config(text="Status: SAFE ✅", fg="green")

    # Update every 1 second
    root.after(1000, update_values)

# ------------------------
# Start Updating
# ------------------------
update_values()
root.mainloop()
