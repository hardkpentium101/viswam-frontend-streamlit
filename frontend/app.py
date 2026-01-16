import streamlit as st
import requests
from datetime import datetime
from pages.auth import login_page, signup_page

# ================== CONFIG ==================
st.set_page_config(
    page_title="Viswam.ai",
    layout="wide",
    initial_sidebar_state="collapsed"
)

API_BASE = "https://api.corpus.swecha.org/api/v1"

# ================== SESSION STATE ==================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "token" not in st.session_state:
    st.session_state.token = None

if "auth_page" not in st.session_state:
    st.session_state.auth_page = "login"

# ================== API HELPERS ==================
def get_profile(token):
    res = requests.get(
        f"{API_BASE}/auth/me",
        headers={
            "Authorization": f"Bearer {token}",
            "accept": "application/json"
        },
        timeout=15
    )
    res.raise_for_status()
    return res.json()


def upload_media(token, uploaded_file, payload):
    headers = {
        "Authorization": f"Bearer {token}",
        "accept": "application/json"
    }

    files = {
        "file": (
            uploaded_file.name,
            uploaded_file.getvalue(),
            uploaded_file.type
        )
    }

    data = {
        "title": payload["title"],
        "description": payload.get("description", ""),
        "media_type": payload["media_type"],
        "language": payload.get("language"),
        "release_rights": payload.get("release_rights"),
        "source_label": payload.get("source_label", ""),
        "source_url": payload.get("source_url", "")
    }

    if payload.get("lat") is not None:
        data["latitude"] = str(payload["lat"])
        data["longitude"] = str(payload["lon"])

    for cid in payload.get("category_ids", []):
        data.setdefault("category_ids", []).append(cid)

    return requests.post(
        f"{API_BASE}/media/upload",
        headers=headers,
        files=files,
        data=data,
        timeout=60
    )

# ================== MAIN APP ==================
def main_app():
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        st.header("VISWAM.AI")

    tab1, tab2 = st.tabs(["Upload", "Profile"])

    # ---------- UPLOAD TAB ----------
    with tab1:
        st.subheader("Upload Media")

        with st.form("upload"):
            title = st.text_input("Title *")
            description = st.text_area("Description")

            media_type = st.selectbox(
                "Media Type",
                ["image", "video", "audio", "text"]
            )

            uploaded_file = st.file_uploader(
                "File *",
                type=["jpg", "jpeg", "png", "mp4", "mp3", "wav", "txt"]
            )

            language = st.selectbox(
                "Language",
                ["assamese", "english", "hindi", "telugu"]
            )

            release_rights = st.selectbox(
                "Release Rights",
                ["creator", "organization"]
            )

            loc = st.checkbox("Add location")
            if loc:
                lat = st.number_input("Latitude", value=17.385)
                lon = st.number_input("Longitude", value=78.4867)
            else:
                lat = lon = None

            category_ids = st.multiselect("Categories (UUIDs)", [])

            source_label = st.text_input("Source Label")
            source_url = st.text_input("Source URL")

            submit = st.form_submit_button("Upload")

        if submit:
            if not title or not uploaded_file:
                st.error("Title and file required")
            else:
                payload = {
                    "title": title,
                    "description": description,
                    "media_type": media_type,
                    "language": language,
                    "release_rights": release_rights,
                    "category_ids": category_ids,
                    "source_label": source_label,
                    "source_url": source_url,
                    "lat": lat,
                    "lon": lon
                }

                with st.spinner("Uploading..."):
                    res = upload_media(
                        st.session_state.token,
                        uploaded_file,
                        payload
                    )

                if res.status_code in (200, 201):
                    st.success("Upload successful 🎉")
                    st.json(res.json())
                else:
                    st.error("Upload failed")
                    st.code(res.text)

    # ---------- PROFILE TAB ----------
    with tab2:
        st.subheader("My Profile")

        try:
            user = get_profile(st.session_state.token)

            st.markdown(f"### {user.get('name', '—')}")
            st.caption(f"@{user.get('username', '—')}")

            st.divider()

            st.write("**Phone:**", user.get("phone", "—"))
            st.write("**Email:**", user.get("email", "—"))
            st.write("**Gender:**", user.get("gender", "—"))
            st.write("**DOB:**", user.get("date_of_birth", "—"))
            st.write("**Current Place:**", user.get("current_place", "—"))

            st.divider()

            st.subheader("Account Status")
            st.write("Active:", "✅" if user.get("is_active") else "❌")
            st.write("Consent:", "✅" if user.get("has_given_consent") else "❌")

            def fmt(ts):
                if not ts:
                    return "—"
                return datetime.fromisoformat(ts).strftime("%d %b %Y %H:%M")
            
            st.divider()
            
            st.subheader("Metadata")
            st.write("Last Login:", fmt(user.get("last_login_at")))
            st.write("Created At:", fmt(user.get("created_at")))
            st.write("Updated At:", fmt(user.get("updated_at")))

        except Exception as e:
            st.error("Failed to load profile")
            st.code(str(e))

    st.divider()
    if st.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.token = None
        st.session_state.auth_page = "login"
        st.rerun()

# ================== ROUTER ==================
if not st.session_state.logged_in:
    if st.session_state.auth_page == "login":
        login_page()
    else:
        signup_page()
else:
    main_app()
