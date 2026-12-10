import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

DB_PATH = "student_performance.db"
CSV_PATH = "StudentPerformanceFactors.csv"

APP_CSS = """
<style>
.stApp {
    background-color: #ffffff;
    color: #000000;
}
h1, h2, h3, h4, h5, h6, p, label, span, div {
    color: #000000 !important;
}
section[data-testid="stSidebar"] {
    background-color: #f7f7f7;
    border-right: 1px solid #000000;
}
div[data-testid="stMetric"] {
    background-color: #f7f7f7;
    border: 1px solid #000000;
    border-radius: 6px;
    padding: 10px;
}
.stButton>button, .stDownloadButton>button {
    background-color: #000000;
    color: #ffffff !important;
    border: 1px solid #000000;
    border-radius: 6px;
    font-weight: 600;
}
.stButton>button *, .stDownloadButton>button * {
    color: #ffffff !important;
}
div[data-testid="stForm"] {
    background-color: #ffffff;
    border: 1px solid #000000;
    border-radius: 8px;
    padding: 15px;
}
hr {
    border-top: 1px solid #000000;
}
.stTabs [data-baseweb="tab"] {
    color: #000000;
}
thead tr th {
    background-color: #000000 !important;
    color: #ffffff !important;
}
div[data-testid="stMultiSelect"] > div > div {
    border-radius: 6px;
}
div[data-testid="column"]:nth-of-type(1) div[data-baseweb="tag"] {
    background-color: #2563eb !important;
    border-color: #2563eb !important;
}
div[data-testid="column"]:nth-of-type(2) div[data-baseweb="tag"] {
    background-color: #0d9488 !important;
    border-color: #0d9488 !important;
}
div[data-testid="column"]:nth-of-type(3) div[data-baseweb="tag"] {
    background-color: #f97316 !important;
    border-color: #f97316 !important;
}
div[data-testid="column"]:nth-of-type(4) div[data-baseweb="tag"] {
    background-color: #7c3aed !important;
    border-color: #7c3aed !important;
}
div[data-baseweb="tag"] span, div[data-baseweb="tag"] svg {
    color: #ffffff !important;
    fill: #ffffff !important;
}
div[data-testid="stMultiSelect"] div[data-baseweb="select"]:focus-within > div {
    border-color: #2563eb !important;
    box-shadow: none !important;
}
</style>
"""

DB_COLUMNS = [
    "Student_ID", "Gender", "Age", "Hours_Studied", "Attendance",
    "Parental_Involvement", "Access_to_Resources", "Extracurricular_Activities",
    "Sleep_Hours", "Previous_Scores", "Motivation_Level", "Internet_Access",
    "Tutoring_Sessions", "Family_Income", "Teacher_Quality", "School_Type",
    "Peer_Influence", "Physical_Activity", "Learning_Disabilities",
    "Parental_Education_Level", "Distance_from_Home", "Exam_Score",
    "Study_Efficiency", "Performance_Category",
]


def performance_label(score):
    if score >= 80:
        return "Excellent"
    if score >= 60:
        return "Good"
    return "Needs Improvement"


@st.cache_data
def load_raw_dataset():
    df = pd.read_csv(CSV_PATH)
    for col in ["Teacher_Quality", "Parental_Education_Level", "Distance_from_Home"]:
        df[col] = df[col].fillna(df[col].mode()[0])
    df["Study_Efficiency"] = (df["Exam_Score"] / df["Hours_Studied"].replace(0, np.nan)).round(2)
    df["Study_Efficiency"] = df["Study_Efficiency"].fillna(0)
    df["Performance_Category"] = df["Exam_Score"].apply(performance_label)
    return df


def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def init_database(df):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS students (
            Student_ID TEXT PRIMARY KEY,
            Gender TEXT,
            Age INTEGER,
            Hours_Studied INTEGER,
            Attendance INTEGER,
            Parental_Involvement TEXT,
            Access_to_Resources TEXT,
            Extracurricular_Activities TEXT,
            Sleep_Hours INTEGER,
            Previous_Scores INTEGER,
            Motivation_Level TEXT,
            Internet_Access TEXT,
            Tutoring_Sessions INTEGER,
            Family_Income TEXT,
            Teacher_Quality TEXT,
            School_Type TEXT,
            Peer_Influence TEXT,
            Physical_Activity INTEGER,
            Learning_Disabilities TEXT,
            Parental_Education_Level TEXT,
            Distance_from_Home TEXT,
            Exam_Score INTEGER,
            Study_Efficiency REAL,
            Performance_Category TEXT
        )
        """
    )
    conn.commit()

    row_count = cur.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    if row_count == 0:
        records = []
        for i, row in df.iterrows():
            student_id = f"STU{i + 1:05d}"
            records.append((
                student_id, row["Gender"], None, int(row["Hours_Studied"]),
                int(row["Attendance"]), row["Parental_Involvement"],
                row["Access_to_Resources"], row["Extracurricular_Activities"],
                int(row["Sleep_Hours"]), int(row["Previous_Scores"]),
                row["Motivation_Level"], row["Internet_Access"],
                int(row["Tutoring_Sessions"]), row["Family_Income"],
                row["Teacher_Quality"], row["School_Type"], row["Peer_Influence"],
                int(row["Physical_Activity"]), row["Learning_Disabilities"],
                row["Parental_Education_Level"], row["Distance_from_Home"],
                int(row["Exam_Score"]), float(row["Study_Efficiency"]),
                row["Performance_Category"],
            ))
        cur.executemany(
            f"INSERT INTO students VALUES ({', '.join(['?'] * len(DB_COLUMNS))})",
            records,
        )
        conn.commit()
    conn.close()


def fetch_all_students():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM students", conn)
    conn.close()
    return df


def fetch_student_by_id(student_id):
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT * FROM students WHERE Student_ID = ?", conn, params=(student_id,)
    )
    conn.close()
    return df


def next_student_id():
    conn = get_connection()
    row = conn.execute("SELECT COUNT(*) FROM students").fetchone()
    conn.close()
    return f"STU{row[0] + 1:05d}"


def insert_student(values):
    conn = get_connection()
    conn.execute(
        f"INSERT INTO students VALUES ({', '.join(['?'] * len(DB_COLUMNS))})",
        values,
    )
    conn.commit()
    conn.close()


def update_student(student_id, field_values):
    conn = get_connection()
    assignments = ", ".join(f"{col} = ?" for col in field_values.keys())
    params = list(field_values.values()) + [student_id]
    conn.execute(f"UPDATE students SET {assignments} WHERE Student_ID = ?", params)
    conn.commit()
    conn.close()


def delete_student(student_id):
    conn = get_connection()
    conn.execute("DELETE FROM students WHERE Student_ID = ?", (student_id,))
    conn.commit()
    conn.close()


st.set_page_config(page_title="Student Performance Analytics and Management System", layout="wide")
st.markdown(APP_CSS, unsafe_allow_html=True)

raw_df = load_raw_dataset()
init_database(raw_df)

st.title("📚 Student Performance Analytics and Management System")
st.caption("Built with NumPy, Pandas, Matplotlib, SQLite and Streamlit")

tab1, tab2, tab3 = st.tabs([
    "🧮 NumPy & Pandas", "📊 Exploration & Visuals", "🗄️ Database & CRUD"
])

with tab1:
    st.subheader("First Ten Student Records")
    st.dataframe(raw_df.head(10), width='stretch')

    st.subheader("Dataset Information")
    info_col1, info_col2 = st.columns(2)
    with info_col1:
        st.write(f"Rows: **{raw_df.shape[0]}**  |  Columns: **{raw_df.shape[1]}**")
        st.write("Column data types")
        st.dataframe(raw_df.dtypes.astype(str).rename("dtype"), width='stretch')
    with info_col2:
        st.write("Missing values per column (before cleaning)")
        original_df = pd.read_csv(CSV_PATH)
        st.dataframe(original_df.isnull().sum().rename("missing_count"), width='stretch')
        st.success("Missing categorical values were filled with the most frequent value in each column.")

    st.subheader("NumPy Calculations on Exam_Score and Hours_Studied")
    exam_scores = raw_df["Exam_Score"].to_numpy()
    hours_studied = raw_df["Hours_Studied"].to_numpy()

    mean_score = np.mean(exam_scores)
    median_score = np.median(exam_scores)
    std_score = np.std(exam_scores)
    min_hours = np.min(hours_studied)
    max_hours = np.max(hours_studied)
    above_80 = int(np.sum(exam_scores > 80))

    m1, m2, m3, m4, m5, m6 = st.columns(6)
    m1.metric("Mean Score", f"{mean_score:.2f}")
    m2.metric("Median Score", f"{median_score:.2f}")
    m3.metric("Std Dev", f"{std_score:.2f}")
    m4.metric("Min Hours Studied", f"{min_hours}")
    m5.metric("Max Hours Studied", f"{max_hours}")
    m6.metric("Students Scoring > 80", f"{above_80}")

    st.subheader("Engineered Columns")
    st.dataframe(
        raw_df[["Hours_Studied", "Exam_Score", "Study_Efficiency", "Performance_Category"]].head(10),
        width='stretch',
    )

with tab2:
    st.subheader("Overall Statistics")
    s1, s2, s3 = st.columns(3)
    s1.metric("Average Exam Score", f"{raw_df['Exam_Score'].mean():.2f}")
    s2.metric("Average Attendance", f"{raw_df['Attendance'].mean():.2f}")
    s3.metric("Average Hours Studied", f"{raw_df['Hours_Studied'].mean():.2f}")

    st.subheader("Filters")
    f1, f2, f3, f4 = st.columns(4)
    genders = f1.multiselect("Gender", sorted(raw_df["Gender"].unique()), default=list(raw_df["Gender"].unique()))
    involvement = f2.multiselect(
        "Parental Involvement", sorted(raw_df["Parental_Involvement"].unique()),
        default=list(raw_df["Parental_Involvement"].unique()),
    )
    resources = f3.multiselect(
        "Access to Resources", sorted(raw_df["Access_to_Resources"].unique()),
        default=list(raw_df["Access_to_Resources"].unique()),
    )
    motivation = f4.multiselect(
        "Motivation Level", sorted(raw_df["Motivation_Level"].unique()),
        default=list(raw_df["Motivation_Level"].unique()),
    )

    filtered_df = raw_df[
        raw_df["Gender"].isin(genders)
        & raw_df["Parental_Involvement"].isin(involvement)
        & raw_df["Access_to_Resources"].isin(resources)
        & raw_df["Motivation_Level"].isin(motivation)
    ]
    st.write(f"Showing **{len(filtered_df)}** of {len(raw_df)} students after filtering.")

    st.subheader("Visualizations")
    plt.rcParams.update({
        "figure.facecolor": "#ffffff",
        "axes.facecolor": "#ffffff",
        "axes.edgecolor": "#000000",
        "axes.labelcolor": "#000000",
        "text.color": "#000000",
        "xtick.color": "#000000",
        "ytick.color": "#000000",
    })

    bar_palette = ["#2563eb", "#f97316", "#10b981", "#8b5cf6"]
    pie_palette = ["#14b8a6", "#f97316", "#6366f1", "#ec4899"]
    hist_color = "#7c3aed"
    scatter_color = "#0d9488"

    v1, v2 = st.columns(2)
    with v1:
        fig, ax = plt.subplots()
        gender_avg = filtered_df.groupby("Gender")["Exam_Score"].mean()
        ax.bar(
            gender_avg.index, gender_avg.values,
            color=bar_palette[: len(gender_avg)], edgecolor="#000000", linewidth=1.2,
        )
        ax.set_title("Average Exam Score by Gender")
        ax.set_ylabel("Average Exam Score")
        st.pyplot(fig)

    with v2:
        fig, ax = plt.subplots()
        category_counts = filtered_df["Performance_Category"].value_counts()
        ax.pie(
            category_counts.values, labels=category_counts.index, autopct="%1.1f%%",
            colors=pie_palette[: len(category_counts)],
            textprops={"color": "#000000"},
            wedgeprops={"edgecolor": "#ffffff", "linewidth": 1.5},
        )
        ax.set_title("Performance Category Distribution")
        st.pyplot(fig)

    v3, v4 = st.columns(2)
    with v3:
        fig, ax = plt.subplots()
        ax.hist(filtered_df["Exam_Score"], bins=20, color=hist_color, edgecolor="#000000", linewidth=1.0, alpha=0.85)
        ax.set_title("Exam Score Distribution")
        ax.set_xlabel("Exam Score")
        ax.set_ylabel("Number of Students")
        st.pyplot(fig)

    with v4:
        fig, ax = plt.subplots()
        ax.scatter(
            filtered_df["Hours_Studied"], filtered_df["Exam_Score"],
            c=scatter_color, edgecolors="#000000", linewidth=0.4, alpha=0.65,
        )
        ax.set_title("Hours Studied vs Exam Score")
        ax.set_xlabel("Hours Studied")
        ax.set_ylabel("Exam Score")
        st.pyplot(fig)

    st.subheader("Average Exam Score by Parental Involvement")
    summary_table = filtered_df.groupby("Parental_Involvement")["Exam_Score"].mean().round(2).reset_index()
    summary_table.columns = ["Parental Involvement", "Average Exam Score"]
    st.dataframe(summary_table, width='stretch')

    st.download_button(
        "⬇️ Download Filtered Records as CSV",
        data=filtered_df.to_csv(index=False).encode("utf-8"),
        file_name="filtered_student_records.csv",
        mime="text/csv",
    )

with tab3:
    st.subheader("Student Records")
    students_df = fetch_all_students()
    st.dataframe(students_df, width='stretch', height=300)

    st.subheader("🔍 Search by Student ID")
    search_id = st.text_input("Enter Student ID to search", key="search_box")
    if search_id:
        result = fetch_student_by_id(search_id.strip())
        if result.empty:
            st.warning("No student found with that ID.")
        else:
            st.dataframe(result, width='stretch')

    st.divider()
    create_col, update_col, delete_col = st.columns(3)

    with create_col:
        st.subheader("➕ Add Student")
        with st.form("add_student_form", clear_on_submit=True):
            gender = st.selectbox("Gender", ["Male", "Female"])
            age = st.number_input("Age", min_value=10, max_value=30, value=18)
            hours_studied = st.number_input("Hours Studied", min_value=0, max_value=60, value=20)
            attendance = st.number_input("Attendance (%)", min_value=0, max_value=100, value=80)
            exam_score = st.number_input("Exam Score", min_value=0, max_value=100, value=70)
            sleep_hours = st.number_input("Sleep Hours", min_value=0, max_value=14, value=7)
            previous_scores = st.number_input("Previous Scores", min_value=0, max_value=100, value=70)
            tutoring_sessions = st.number_input("Tutoring Sessions", min_value=0, max_value=10, value=1)
            physical_activity = st.number_input("Physical Activity", min_value=0, max_value=10, value=3)
            parental_involvement = st.selectbox("Parental Involvement", ["Low", "Medium", "High"])
            access_to_resources = st.selectbox("Access to Resources", ["Low", "Medium", "High"])
            extracurricular = st.selectbox("Extracurricular Activities", ["Yes", "No"])
            motivation_level = st.selectbox("Motivation Level", ["Low", "Medium", "High"])
            internet_access = st.selectbox("Internet Access", ["Yes", "No"])
            family_income = st.selectbox("Family Income", ["Low", "Medium", "High"])
            teacher_quality = st.selectbox("Teacher Quality", ["Low", "Medium", "High"])
            school_type = st.selectbox("School Type", ["Public", "Private"])
            peer_influence = st.selectbox("Peer Influence", ["Positive", "Neutral", "Negative"])
            learning_disabilities = st.selectbox("Learning Disabilities", ["Yes", "No"])
            parental_education = st.selectbox("Parental Education Level", ["High School", "College", "Postgraduate"])
            distance_from_home = st.selectbox("Distance from Home", ["Near", "Moderate", "Far"])
            submitted = st.form_submit_button("Add Record")

            if submitted:
                new_id = next_student_id()
                efficiency = round(exam_score / hours_studied, 2) if hours_studied else 0
                category = performance_label(exam_score)
                values = (
                    new_id, gender, int(age), int(hours_studied), int(attendance),
                    parental_involvement, access_to_resources, extracurricular,
                    int(sleep_hours), int(previous_scores), motivation_level,
                    internet_access, int(tutoring_sessions), family_income,
                    teacher_quality, school_type, peer_influence,
                    int(physical_activity), learning_disabilities,
                    parental_education, distance_from_home, int(exam_score),
                    float(efficiency), category,
                )
                insert_student(values)
                st.success(f"Added student {new_id}.")
                st.rerun()

    with update_col:
        st.subheader("✏️ Update Student")
        update_id = st.text_input("Student ID to update", key="update_box")
        if update_id:
            existing = fetch_student_by_id(update_id.strip())
            if existing.empty:
                st.warning("No student found with that ID.")
            else:
                record = existing.iloc[0]
                with st.form("update_student_form"):
                    new_hours = st.number_input("Hours Studied", min_value=0, max_value=60, value=int(record["Hours_Studied"]))
                    new_attendance = st.number_input("Attendance (%)", min_value=0, max_value=100, value=int(record["Attendance"]))
                    new_score = st.number_input("Exam Score", min_value=0, max_value=100, value=int(record["Exam_Score"]))
                    new_motivation = st.selectbox(
                        "Motivation Level", ["Low", "Medium", "High"],
                        index=["Low", "Medium", "High"].index(record["Motivation_Level"]) if record["Motivation_Level"] in ["Low", "Medium", "High"] else 0,
                    )
                    update_submitted = st.form_submit_button("Save Changes")

                    if update_submitted:
                        new_efficiency = round(new_score / new_hours, 2) if new_hours else 0
                        new_category = performance_label(new_score)
                        update_student(update_id.strip(), {
                            "Hours_Studied": int(new_hours),
                            "Attendance": int(new_attendance),
                            "Exam_Score": int(new_score),
                            "Motivation_Level": new_motivation,
                            "Study_Efficiency": float(new_efficiency),
                            "Performance_Category": new_category,
                        })
                        st.success(f"Updated student {update_id.strip()}.")
                        st.rerun()

    with delete_col:
        st.subheader("🗑️ Delete Student")
        delete_id = st.text_input("Student ID to delete", key="delete_box")
        if st.button("Delete Record"):
            if delete_id:
                existing = fetch_student_by_id(delete_id.strip())
                if existing.empty:
                    st.warning("No student found with that ID.")
                else:
                    delete_student(delete_id.strip())
                    st.success(f"Deleted student {delete_id.strip()}.")
                    st.rerun()
            else:
                st.info("Enter a Student ID first.")
