import json
import os
import re
import subprocess
import streamlit as st

st.set_page_config(
    page_title="Appium Behave Test Runner",
    page_icon="📱",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def load_device_profiles() -> list[str]:
    """Return the configured device profile names."""
    config_path = os.path.join("config", "capabilities.json")
    with open(config_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return list(data.get("devices", {}).keys())


def discover_scenarios(features_dir: str = "features") -> dict[str, str]:
    """Map display labels to scenario names found under a feature directory."""
    scenarios = {}
    for root, _, files in os.walk(features_dir):
        for file in sorted(files):
            if file.endswith(".feature"):
                filepath = os.path.join(root, file)
                with open(filepath, "r", encoding="utf-8") as f:
                    for line in f:
                        stripped = line.strip()
                        if stripped.startswith(("Scenario:", "Scenario Outline:")):
                            name = stripped.split(":", 1)[1].strip()
                            label = f"[{file}] {name}"
                            scenarios[label] = name
    return scenarios


st.title("📱 Mobile Automation Runner (Appium + Behave)")
st.markdown("Select target mobile devices and test scenarios below, then click **Run Selected Tests**.")

col1, col2 = st.columns(2)

scenario_map = discover_scenarios()
with col1:
    selected_labels = st.multiselect(
        "1. Select Test Cases (Checkboxes)",
        options=list(scenario_map.keys()),
        default=list(scenario_map.keys()),
        placeholder="Choose one or more test scenarios...",
    )

device_profiles = load_device_profiles()
with col2:
    selected_devices = st.multiselect(
        "2. Select Mobile Options (Android / iOS)",
        options=device_profiles,
        default=[device_profiles[0]] if device_profiles else [],
        placeholder="Choose target devices/emulators...",
    )

run_clicked = st.button("▶ Run Selected Tests", type="primary", use_container_width=True)

if run_clicked:
    if not selected_labels or not selected_devices:
        st.error("Please select at least one test case and one mobile device option.")
    else:
        escaped_names = [re.escape(scenario_map[lbl]) for lbl in selected_labels]
        name_regex = f"^({'|'.join(escaped_names)})$"

        log_output_box = st.empty()
        full_logs = ""

        for device in selected_devices:
            header = f"\n==================== RUNNING ON: {device} ====================\n"
            full_logs += header
            log_output_box.code(full_logs, language="text")

            cmd = [
                "behave",
                "--name",
                name_regex,
                "-D",
                f"device={device}",
            ]

            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
            )

            for line in iter(process.stdout.readline, ""):
                full_logs += line
                log_output_box.code(full_logs, language="text")

            process.wait()

        st.success("Execution completed!")

        latest_report = os.path.join("reports", "html", "latest_report.html")
        if os.path.exists(latest_report):
            with open(latest_report, "r", encoding="utf-8") as f:
                report_html = f.read()

            st.download_button(
                label="⬇ Download Custom HTML Report",
                data=report_html,
                file_name="appium_execution_report.html",
                mime="text/html",
            )
            st.subheader("Live Execution Report")
            st.components.v1.html(report_html, height=750, scrolling=True)
        else:
            st.warning("Report file not found. Check execution logs above.")
