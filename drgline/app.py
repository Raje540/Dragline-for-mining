import streamlit as st
import cv2
import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
from ultralytics import YOLO
from dragline_bucket import get_bucket_data

st.set_page_config(page_title="Dragline Smart Command Center", layout="wide")

# ---------------- LOAD MODELS ----------------
human_model = YOLO("yolov8n.pt")
boulder_model = YOLO("boulder_best_final.pt")
crater_model = YOLO("crater_final-2.pt")

st.title("🚜 Dragline Intelligent Guidance Dashboard")

# ================= ROW 1 =================
col1, col2 = st.columns(2)

# -------- BUCKET MONITORING --------
with col1:
    st.subheader("🪣 Bucket Monitoring")

    bucket_height, swing_angle, status, color = get_bucket_data()

    st.metric("Bucket Height (m)", bucket_height)
    st.metric("Swing Angle (°)", swing_angle)

    if status == "SAFE":
        st.success("Bucket Status: SAFE")
    elif status == "WARNING":
        st.warning("Bucket Status: WARNING")
    else:
        st.error("Bucket Status: DANGER")

# -------- HUMAN DETECTION --------
with col2:
    st.subheader("🧍 Human Detection")

    human_image = st.file_uploader(
        "Upload Image for Human Detection",
        type=["jpg", "png", "jpeg"],
        key="human"
    )

    human_detected = False

    if human_image:
        file_bytes = np.asarray(bytearray(human_image.read()), dtype=np.uint8)
        image = cv2.imdecode(file_bytes, 1)

        results = human_model(image)

        for r in results:
            for box in r.boxes:
                label = human_model.names[int(box.cls[0])]
                conf = float(box.conf[0])

                if label == "person" and conf > 0.5:
                    human_detected = True
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    cv2.rectangle(image, (x1,y1), (x2,y2), (0,0,255), 2)
                    cv2.putText(image, "HUMAN - STOP",
                                (x1,y1-10),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                0.6,
                                (0,0,255), 2)

        st.image(image, channels="BGR")

        if human_detected:
            st.error("🚨 Human detected in operating zone!")
        else:
            st.success("No humans detected.")

# ================= TERRAIN DETECTION =================
st.markdown("---")
st.subheader("🪨 Boulder & Crater Detection")

terrain_image = st.file_uploader(
    "Upload Terrain Image",
    type=["jpg", "png", "jpeg"],
    key="terrain"
)

obstacles = []
boulder_count = 0
crater_count = 0

if terrain_image:
    file_bytes = np.asarray(bytearray(terrain_image.read()), dtype=np.uint8)
    image = cv2.imdecode(file_bytes, 1)

    boulder_results = boulder_model(image)
    crater_results = crater_model(image)

    # Boulder
    for r in boulder_results:
        for box in r.boxes:
            conf = float(box.conf[0])
            if conf > 0.5:
                boulder_count += 1
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                cv2.rectangle(image, (x1,y1), (x2,y2), (0,255,255), 2)
                cv2.putText(image, "BOULDER",
                            (x1,y1-10),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.6,
                            (0,255,255), 2)
                obstacles.append((x1//50, y1//50))

    # Crater
    for r in crater_results:
        for box in r.boxes:
            conf = float(box.conf[0])
            if conf > 0.5:
                crater_count += 1
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                cv2.rectangle(image, (x1,y1), (x2,y2), (255,0,0), 2)
                cv2.putText(image, "CRATER",
                            (x1,y1-10),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.6,
                            (255,0,0), 2)
                obstacles.append((x1//50, y1//50))

    st.image(image, channels="BGR")

# ================= QR NAVIGATION =================
st.markdown("---")
st.subheader("📷 QR Navigation Target")

qr_target = None

qr_image = st.file_uploader(
    "Upload QR Code Image",
    type=["jpg", "png", "jpeg"],
    key="qr"
)

if qr_image:
    file_bytes = np.asarray(bytearray(qr_image.read()), dtype=np.uint8)
    qr_img = cv2.imdecode(file_bytes, 1)

    detector = cv2.QRCodeDetector()
    data, bbox, _ = detector.detectAndDecode(qr_img)

    if data:
        st.success(f"QR Data: {data}")

        try:
            parts = data.split(",")
            x = int(parts[1].split(":")[1])
            y = int(parts[2].split(":")[1])
            qr_target = (x, y)

            st.info(f"Navigation Target: {qr_target}")

        except:
            st.error("QR format is correct")
    else:
        st.warning("No QR detected.")

# ================= PATH PLANNING =================
st.markdown("---")
st.subheader("🗺 Path Planning (Dijkstra)")

grid_size = 12
G = nx.grid_2d_graph(grid_size, grid_size)

for obs in obstacles:
    if obs in G:
        G.remove_node(obs)

start = (0, 0)

if qr_target:
    end = qr_target
else:
    end = (grid_size-1, grid_size-1)

risk_score = (boulder_count * 2) + (crater_count * 3)

if start in G and end in G:
    try:
        path = nx.dijkstra_path(G, start, end)

        pos = dict((n, n) for n in G.nodes())
        fig, ax = plt.subplots(figsize=(5,5))

        nx.draw(G, pos, node_size=20, ax=ax)

        # Draw path
        nx.draw_networkx_nodes(G, pos,
                               nodelist=path,
                               node_color='red',
                               node_size=60,
                               ax=ax)

        # Draw QR Target Marker
        nx.draw_networkx_nodes(G, pos,
                               nodelist=[end],
                               node_color='green',
                               node_size=150,
                               ax=ax)

        st.pyplot(fig)

        st.info(f"Optimized Path Length: {len(path)}")

    except:
        st.error("No safe path available.")
else:
    st.warning("Start or Target blocked.")

# ================= ADVANCED INTELLIGENT FEEDBACK =================
st.markdown("---")
st.subheader("🤖 Advanced Intelligent System Feedback")

# ----- Risk Classification -----
if risk_score == 0:
    risk_level = "LOW"
elif risk_score <= 6:
    risk_level = "MODERATE"
elif risk_score <= 12:
    risk_level = "HIGH"
else:
    risk_level = "CRITICAL"

st.metric("Risk Score", risk_score)
st.metric("Risk Level", risk_level)

# ----- Multi-Factor Decision Engine -----
recommendations = []

if human_detected:
    recommendations.append("🚨 Immediate halt. Human detected in operating radius.")
    recommendations.append("Disable bucket swing until area is cleared.")

if crater_count > 0:
    recommendations.append("🕳 Avoid crater zones. Reinforce ground stability before digging.")

if boulder_count > 3:
    recommendations.append("🪨 Multiple obstructions detected. Consider alternate excavation angle.")

if abs(swing_angle) > 50:
    recommendations.append("⚠ Reduce swing angle to improve structural stability.")

if bucket_height > 10:
    recommendations.append("📉 Lower bucket height to maintain safe center of gravity.")

if not human_detected and risk_score < 5 and abs(swing_angle) < 50:
    recommendations.append("✅ Conditions stable. Safe to proceed with excavation.")

# ----- Efficiency Insight -----
if risk_score < 5 and crater_count == 0:
    recommendations.append("📈 Terrain favorable. Optimal excavation efficiency expected.")

if risk_score > 10:
    recommendations.append("📊 High terrain resistance. Fuel consumption likely to increase.")

# ----- Display Recommendations -----
for rec in recommendations:
    if "🚨" in rec:
        st.error(rec)
    elif "⚠" in rec or "🕳" in rec or "🪨" in rec:
        st.warning(rec)
    elif "📉" in rec or "📊" in rec:
        st.info(rec)
    else:
        st.success(rec)