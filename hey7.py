import streamlit as st
from PIL import Image, ImageDraw
from io import BytesIO
import gdown
import os
import pandas as pd
import smtplib
from email.message import EmailMessage
from my_fonts import load_font, fonts_dict

# -----------------------------
# EMAIL FUNCTION
# -----------------------------
def send_email(receiver_email, pdf_data, student_name):

    sender_email = "sundramt2208@gmail.com"
    sender_password = "fpfy qjtr yfon twnu"

    msg = EmailMessage()
    msg["Subject"] = "Your Event Certificate"
    msg["From"] = sender_email
    msg["To"] = receiver_email

    msg.set_content(f"""
Hello {student_name},

Congratulations!

Your certificate is attached.

Regards  
Sundram Tiwari
""")

    msg.add_attachment(
        pdf_data,
        maintype="application",
        subtype="pdf",
        filename="certificate.pdf"
    )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender_email, sender_password)
        smtp.send_message(msg)

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(page_title="Certificate Generator", layout="centered")
st.title("🎓 Certificate Generator")

# -----------------------------
# TEMPLATE
# -----------------------------
FILE_ID = "1oNZE8d6iC4QlOAuxDAJ5qEWkFQxOa_3r"
IMAGE_PATH = "template1.png"

if not os.path.exists(IMAGE_PATH):
    gdown.download(
        url=f"https://drive.google.com/uc?id={FILE_ID}",
        output=IMAGE_PATH,
        quiet=False
    )

template = Image.open(IMAGE_PATH).convert("RGB")

# -----------------------------
# TEXT POSITIONS
# -----------------------------
name_pos = (724, 314)
course_pos = (373, 351)
event_pos = (826, 352)

# -----------------------------
# FONT SETTINGS
# -----------------------------
st.subheader("Font Settings")

font_options = list(fonts_dict.keys())

font_name = st.selectbox(
    "Font",
    font_options,
    index=font_options.index("Florasion") if "Florasion" in font_options else 0
)

font_size = st.slider("Font Size", 20, 80, 30)

font_color = st.color_picker("Font Color", "#000000")

def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

color_rgb = hex_to_rgb(font_color)

# -----------------------------
# DRAW FUNCTION
# -----------------------------
def draw_centered(draw, text, pos, font):

    bbox = draw.textbbox((0, 0), text, font=font)

    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]

    x, y = pos

    draw.text((x - w / 2, y - h / 2), text, font=font, fill=color_rgb)

# -----------------------------
# STUDENT INPUT
# -----------------------------
st.subheader("Student Details")

name = st.text_input("Student Name")
email = st.text_input("Student Email")

# ---------- EVENT ----------
event = st.selectbox(
    "Event",
    ["Cricket", "Volleyball", "Badminton", "Chess"]
)

# ---------- BRANCH ----------
st.markdown("### Branch")

branch_mode = st.radio(
    "Branch input mode",
    ["Select from list", "Enter manually"],
    horizontal=True,
    label_visibility="collapsed"
)

branch_options = [
    "CSE","IT","ECE","EE","EEE","ME","CE",
    "BCA","MCA",
    "AI","DS","CY",
    "HR","FIN","MKT"
]

if branch_mode == "Select from list":
    branch = st.selectbox("Select Branch", branch_options)
else:
    branch = st.text_input("Enter Branch Manually")

# ---------- YEAR ----------
st.markdown("### Year")

year_mode = st.radio(
    "Year input mode",
    ["Select from list", "Enter manually"],
    horizontal=True,
    label_visibility="collapsed"
)

year_options = ["1st","2nd","3rd","4th"]

if year_mode == "Select from list":
    year_raw = st.selectbox("Select Year", year_options)
else:
    year_raw = st.text_input("Enter Year Manually")

# -----------------------------
# GENERATE CERTIFICATE
# -----------------------------
if st.button("Generate Certificate"):

    if not name or not email or not branch or not year_raw:
        st.warning("Please fill all fields")

    else:

        cert = template.copy()
        draw = ImageDraw.Draw(cert)

        font = load_font(font_name, font_size)

        course_text = f"{branch} ({year_raw} Year)"

        draw_centered(draw, name, name_pos, font)
        draw_centered(draw, course_text, course_pos, font)
        draw_centered(draw, event, event_pos, font)

        st.image(cert)

        pdf_buffer = BytesIO()
        cert.save(pdf_buffer, format="PDF")
        pdf_buffer.seek(0)

        st.download_button(
            "Download Certificate",
            pdf_buffer,
            file_name=f"{name}_certificate.pdf",
            mime="application/pdf"
        )

        send_email(email, pdf_buffer.getvalue(), name)

        st.success("Certificate generated and emailed successfully!")

# -----------------------------
# BULK CERTIFICATE GENERATOR
# -----------------------------
st.subheader("Bulk Certificate Generator")

uploaded_file = st.file_uploader("Upload Excel File", type=["xlsx"])

if uploaded_file:

    df = pd.read_excel(uploaded_file)

    st.write("Preview", df.head())

    if st.button("Generate & Send All Certificates"):

        progress = st.progress(0)
        total = len(df)

        for i, row in df.iterrows():

            name = row["Name"]
            email = row["Email"]
            event = row["Event"]
            branch = row["Branch"]
            year_raw = row["Year"]

            cert = template.copy()
            draw = ImageDraw.Draw(cert)

            font = load_font(font_name, font_size)

            course_text = f"{branch} ({year_raw} Year)"

            draw_centered(draw, name, name_pos, font)
            draw_centered(draw, course_text, course_pos, font)
            draw_centered(draw, event, event_pos, font)

            pdf_buffer = BytesIO()
            cert.save(pdf_buffer, format="PDF")
            pdf_buffer.seek(0)

            send_email(email, pdf_buffer.getvalue(), name)

            progress.progress((i+1)/total)

        st.success("All certificates generated and emailed successfully!")

# -----------------------------
# FOOTER
# -----------------------------
st.markdown("""
<div style="position: fixed; bottom: 0; left: 0; right: 0;
background-color: #f8f9fa; padding: 10px;
text-align: center; font-size: 16px;
font-family: Arial; color: #0b5394;">
Made by <b>Asst. Prof. Sundram Tiwari</b>
</div>
""", unsafe_allow_html=True)