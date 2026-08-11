from pathlib import Path

import streamlit as st


def load_navigation_css():

    base_dir = Path(__file__).resolve().parent
    css_path = base_dir / "CSS" / "navigation.css"

    try:
        css = css_path.read_text(
            encoding="utf-8"
        )

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True
        )

    except FileNotFoundError:
        st.error(
            "navigation.css file not found."
        )


def show_navigation():

    # Load navigation CSS
    load_navigation_css()

    # Push hamburger menu to top-right
    menu_column, empty_space = st.columns(
    [1, 12]
    )

    with menu_column:

        with st.popover(
            "☰",
            use_container_width=True,
            key="hamburger_menu"
        ):

            st.markdown(
                "### Navigation"
            )

            if st.button(
                "👤 Profile",
                use_container_width=True,
                key="menu_profile"
            ):
                st.switch_page(
                    "pages/profile.py"
                )

            if st.button(
                "❤️ Health Analysis",
                use_container_width=True,
                key="menu_health"
            ):
                st.switch_page(
                    "pages/HealthStatus.py"
                )

            if st.button(
                "📊 Reports",
                use_container_width=True,
                key="menu_reports"
            ):
                st.switch_page(
                    "pages/reports.py"
                )

            st.divider()

            if st.button(
                "🚪 Logout",
                use_container_width=True,
                key="menu_logout"
            ):

                st.session_state.pop(
                    "user",
                    None
                )

                st.session_state.pop(
                    "password",
                    None
                )

                st.session_state.pop(
                    "athlete_analysis",
                    None
                )

                st.switch_page(
                    "index.py"
                )