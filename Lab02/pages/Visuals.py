# This creates the page for displaying data visualizations.
# It should read data from both 'data.csv' and 'data.json' to create graphs.

import streamlit as st
import pandas as pd
import json # The 'json' module is needed to work with JSON files.
import os   # The 'os' module helps with file system operations.
import matplotlib.pyplot as plt
# PAGE CONFIGURATION
st.set_page_config(
    page_title="Visualizations",
    page_icon="📈",
)

# PAGE TITLE AND INFORMATION
st.title("Exercise Data Visualizations 📈")


# DATA LOADING
# A crucial step is to load the data from the files.
# It's important to add error handling to prevent the app from crashing if a file is empty or missing.

st.divider()
st.header("Raw CSV Data")

# TO DO:
# 1. Load the data from 'data.csv' into a pandas DataFrame.
#    - Use a 'try-except' block or 'os.path.exists' to handle cases where the file doesn't exist.
# 2. Load the data from 'data.json' into a Python dictionary.
#    - Use a 'try-except' block here as well.
csv_file = "data.csv"

if "csv_data" not in st.session_state:
    if os.path.exists(csv_file) and os.path.getsize(csv_file) > 0:
        try:
            df = pd.read_csv(csv_file)
            if set(["Day of the Week", "Minutes"]).issubset(df.columns):
                st.session_state.csv_data = df
            else:
                st.session_state.csv_data = pd.DataFrame(columns=["Day of the Week", "Minutes"])
                st.warning("CSV exists but columns are not correct.")
        except Exception as e:
            st.session_state.csv_data = pd.DataFrame(columns=["Day of the Week", "Minutes"])
            st.warning(f"Error reading CSV: {e}")
    else:
        st.session_state.csv_data = pd.DataFrame(columns=["Day of the Week", "Minutes"])
if not st.session_state.csv_data.empty:
    st.dataframe(st.session_state.csv_data)
else:
    st.info("CSV is empty or missing data.")



json_path = "data.json"

if "json_data" not in st.session_state:
    if os.path.exists(json_path) and os.path.getsize(json_path) > 0:
        try:
            with open(json_path, "r") as f:
                data = json.load(f)
                if isinstance(data, dict) and "data_points" in data:
                    data_points = data["data_points"]  # This is the list of dicts
                    st.session_state.json_data = pd.DataFrame(data_points)
                else:
                    st.session_state.json_data = pd.DataFrame()

        except Exception as e:
            st.session_state.json_data = pd.DataFrame()
            st.warning(f"Error reading JSON: {e}")
    else:
        st.session_state.json_data = pd.DataFrame()


# GRAPH CREATION
# The lab requires you to create 3 graphs: one static and two dynamic.
# You must use both the CSV and JSON data sources at least once.

st.divider()
st.header("Graphs")

# GRAPH 1: STATIC GRAPH
st.subheader("Graph 1: Daily Exercise Minutes") # CHANGE THIS TO THE TITLE OF YOUR GRAPH
# TO DO:
# - Create a static graph (e.g., bar chart, line chart) using st.bar_chart() or st.line_chart().
# - Use data from either the CSV or JSON file.
# - Write a description explaining what the graph shows.
if not st.session_state.csv_data.empty:
    fig, ax = plt.subplots()
    ax.bar(st.session_state.csv_data["Day of the Week"], st.session_state.csv_data["Minutes"])
    ax.set_ylabel("Minutes")
    ax.set_title("Daily Exercise Minutes")
    st.pyplot(fig)  # <-- Streamlit displays the Matplotlib chart
    st.write("This graph displays the amount of exercise for every day of the week.")
else:
    st.info("No CSV data available.")

# GRAPH 2: DYNAMIC GRAPH
st.subheader("Graph 2: Exercise Trend Over Selected Days")  # Title

# Check if CSV data exists
if not st.session_state.csv_data.empty:
    # Sort the data by day (important for proper slider indexing)
    days = st.session_state.csv_data["Day of the Week"].tolist()

    # Use a slider instead of multiselect
    # The slider selects a start and end index for the range of days
    start_idx, end_idx = st.slider(  # NEW
        "Select range of days to display:",
        0,
        len(days) - 1,
        (0, len(days) - 1),
        format="%d"
    )

    # Only show the selected range of days
    selected_days = days[start_idx:end_idx + 1]  # Slice the list to match slider selection

    # Filter data based on selected days
    filtered = st.session_state.csv_data[st.session_state.csv_data["Day of the Week"].isin(selected_days)]  # NEW

    # Create the plot
    fig, ax = plt.subplots()
    ax.plot(filtered["Day of the Week"], filtered["Minutes"], marker='o')
    ax.set_ylabel("Minutes")
    ax.set_title("Exercise Trend Over Selected Days")
    st.pyplot(fig)  # NEW

    # Add an explanation
    st.write(""" 
    This graph displays your exercise amounts across the range of days.  
    Use the slider above to change which days are showing.
    """)

else:
    st.info("CSV data is empty. Submit some survey data first.")


# GRAPH 3: DYNAMIC GRAPH
# GRAPH 3: DYNAMIC GRAPH (JSON)
st.subheader("Graph 3 (JSON): Calories Burned by Activity")

# Load JSON data from session state
json_df = st.session_state.get("json_data", pd.DataFrame())

# Check if the JSON DataFrame has data and required columns
if not json_df.empty:
    if "label" in json_df.columns and "value" in json_df.columns:
        # Multiselect for interactive filtering
        exercise_select = st.multiselect(
            "Select exercises to include:",
            options=json_df["label"].tolist(),
            default=json_df["label"].tolist()
        )

        # Filter DataFrame based on selection
        filtered_json_df = json_df[json_df["label"].isin(exercise_select)]

        if not filtered_json_df.empty:
            # Plot
            fig, ax = plt.subplots()
            ax.plot(
                filtered_json_df["label"],
                filtered_json_df["value"],
                marker="o",
                linestyle="-",
                color="green"
            )
            ax.set_ylabel("Calories Burned")
            ax.set_title("Calories Burned per Exercise")
            st.pyplot(fig)

            st.write(
                "This line chart shows the amount of calories burned per exercise. "
                "Use the multiselect above to filter which exercises are displayed."
            )
        else:
            st.info("No exercises selected. Please choose at least one exercise.")
    else:
        st.warning("JSON data does not contain required 'label' and 'value' columns.")
else:
    st.info("JSON data is empty. Please add data to see this chart.")
