import streamlit as st
import pandas as pd
import plotly.express as px

# ---------- Page Configuration ----------
st.set_page_config(
    page_title="Student Performance Analyzer",
    page_icon="📊",
    layout="wide"
)

st.markdown(
    """
    <h1 style='text-align: center; color: #4CAF50;'>
    Student Performance Analytics Dashboard
    </h1>
    """,
    unsafe_allow_html=True
)

# ---------- Load Database ----------
data = pd.read_csv("students.csv")

# ---------- Sidebar Navigation ----------
st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Go to",
    ["Add Student", "View Records", "Analytics Dashboard", "Download Report"]
)

# ---------- Add Student Page ----------
if page == "Add Student":

    st.header("Enter Student Details")

    existing_students = data["Name"].unique()

    name = st.selectbox("Select Student Name", ["New Student"] + list(existing_students))

    if name == "New Student":
        name = st.text_input("Enter New Student Name")

    num_subjects = st.number_input("Number of Subjects", 1, 10)

    subjects = []
    marks_list = []

    for i in range(int(num_subjects)):

        col1, col2 = st.columns(2)

        with col1:
            subject = st.text_input(f"Subject {i+1} Name")

        with col2:
            marks = st.number_input(f"Marks for Subject {i+1}", 0, 100)

        subjects.append(subject)
        marks_list.append(marks)

    if st.button("Add Student Record"):

        new_records = []

        for s, m in zip(subjects, marks_list):
            new_records.append([name, s, m])

        new_data = pd.DataFrame(new_records, columns=["Name", "Subject", "Marks"])

        data = pd.concat([data, new_data], ignore_index=True)

        data.to_csv("students.csv", index=False)

        st.success("Student Record Added Successfully")

# ---------- View Records Page ----------
elif page == "View Records":

    st.subheader("All Student Records")

    st.dataframe(data)

    st.subheader("Search Student")

    search_name = st.text_input("Enter Student Name")

    if search_name:

        student_data = data[data["Name"].str.lower() == search_name.lower()]

        if not student_data.empty:

            st.subheader("Student Marks")

            st.table(student_data)

            st.subheader("Subject Performance")

            chart_data = student_data.set_index("Subject")["Marks"]

            st.bar_chart(chart_data)

        else:
            st.warning("Student not found")

# ---------- Analytics Dashboard ----------
elif page == "Analytics Dashboard":

    st.subheader("📊 Analytics Dashboard")

    # KPI Cards
    total_students = data["Name"].nunique()
    total_subjects = data["Subject"].nunique()
    total_records = len(data)

    col1, col2, col3 = st.columns(3)

    col1.metric("👨‍🎓 Total Students", total_students)
    col2.metric("📚 Total Subjects", total_subjects)
    col3.metric("📊 Total Records", total_records)

    if not data.empty:

        avg_marks = data.groupby("Name")["Marks"].mean().reset_index()
        avg_marks = avg_marks.rename(columns={"Marks": "Average Marks"})

        st.subheader("Average Marks of Students")
        st.dataframe(avg_marks)

        leaderboard = avg_marks.sort_values(by="Average Marks", ascending=False)
        leaderboard["Rank"] = range(1, len(leaderboard) + 1)

        st.subheader("🏆 Student Ranking Leaderboard")
        st.table(leaderboard[["Rank", "Name", "Average Marks"]])

        top_student = leaderboard.iloc[0]

        st.subheader("🥇 Top Student Based on Average")

        st.write(
            "Top Student:",
            top_student["Name"],
            "| Average Marks:",
            round(top_student["Average Marks"], 2)
        )

        # ---------- Tabs Layout ----------
        tab1, tab2 = st.tabs(["📊 Student Analytics", "📈 Subject Analytics"])

        with tab1:

            fig1 = px.bar(
                data.groupby("Name")["Marks"].mean().reset_index(),
                x="Name",
                y="Marks",
                title="Average Marks per Student",
                color="Marks"
            )

            st.plotly_chart(fig1, use_container_width=True)

        with tab2:

            fig2 = px.bar(
                data.groupby("Subject")["Marks"].mean().reset_index(),
                x="Subject",
                y="Marks",
                title="Average Marks per Subject",
                color="Marks"
            )

            st.plotly_chart(fig2, use_container_width=True)

        fig3 = px.line(
            data,
            y="Marks",
            title="Marks Distribution"
        )

        st.plotly_chart(fig3, use_container_width=True)

# ---------- Download Report ----------
elif page == "Download Report":

    st.subheader("📥 Download Student Full Report")

    student_filter = st.text_input("Enter Student Name to Download Report")

    if student_filter:

        student_data = data[data["Name"].str.lower() == student_filter.lower()]

        if not student_data.empty:

            csv = student_data.to_csv(index=False).encode('utf-8')

            st.download_button(
                label="Download Student Report",
                data=csv,
                file_name=f"{student_filter}_full_report.csv",
                mime="text/csv"
            )

        else:
            st.warning("Student not found")