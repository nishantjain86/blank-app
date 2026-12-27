import streamlit as st
import pandas as pd

st.set_page_config(page_title="Excel Data Visualizer", page_icon="📊", layout="wide")

st.title("📊 Excel Data Visualizer")
uploaded_file = st.file_uploader("Upload your Excel file (.xlsx or .xls)", type=["xlsx", "xls"])

if uploaded_file is not None:
    try:
        excel_data = pd.ExcelFile(uploaded_file)
        sheet_names = excel_data.sheet_names
        
        if len(sheet_names) > 1:
            selected_sheet = st.sidebar.selectbox("Select Excel Sheet:", sheet_names)
            df = pd.read_excel(uploaded_file, sheet_name=selected_sheet)
        else:
            df = pd.read_excel(uploaded_file)

        with st.expander("👀 Preview Uploaded Data", expanded=False):
            st.dataframe(df, use_container_width=True)

        columns = df.columns.tolist()

        if len(columns) < 2:
            st.warning("Your Excel file needs at least two columns to plot a graph.")
        else:
            st.sidebar.header("⚙️ Chart & Filter Settings")
            x_col = st.sidebar.selectbox("Select X-Axis Column:", columns, index=0)
            y_col = st.sidebar.selectbox("Select Y-Axis Column:", columns, index=1)

            chart_type = st.sidebar.selectbox(
                "Select Graph Type:",
                ["Line Chart", "Bar Chart", "Scatter Plot", "Area Chart"]
            )

            st.sidebar.divider()
            st.sidebar.subheader("🔍 Filter Selected Columns")

            def apply_column_filter(dataframe, col_name, key_prefix):
                with st.sidebar.expander(f"Filter: {col_name}", expanded=True):
                    if pd.api.types.is_numeric_dtype(dataframe[col_name]):
                        clean_col = dataframe[col_name].dropna()
                        min_val, max_val = float(clean_col.min()), float(clean_col.max())

                        if min_val == max_val:
                            st.info(f"All values in '{col_name}' are {min_val}.")
                            return dataframe
                        else:
                            selected_range = st.slider(
                                f"Select range for {col_name}:",
                                min_value=min_val,
                                max_value=max_val,
                                value=(min_val, max_val),
                                key=f"{key_prefix}_slider"
                            )
                            return dataframe[
                                (dataframe[col_name] >= selected_range[0]) & 
                                (dataframe[col_name] <= selected_range[1])
                            ]
                    else:
                        unique_vals = dataframe[col_name].dropna().unique().tolist()
                        select_all = st.checkbox("Select All", value=True, key=f"{key_prefix}_all")
                        selected_vals = []
                        with st.container(height=180):
                            for val in unique_vals:
                                if st.checkbox(str(val), value=select_all, key=f"{key_prefix}_{val}"):
                                    selected_vals.append(val)
                        return dataframe[dataframe[col_name].isin(selected_vals)]

            filtered_df = apply_column_filter(df, x_col, "x_filter")
            if y_col != x_col:
                filtered_df = apply_column_filter(filtered_df, y_col, "y_filter")

            st.subheader(f"{chart_type}: {y_col} vs {x_col}")

            if filtered_df.empty:
                st.warning("⚠️ No data matches your selected filter criteria.")
            else:
                if chart_type == "Line Chart":
                    st.line_chart(filtered_df, x=x_col, y=y_col)
                elif chart_type == "Bar Chart":
                    st.bar_chart(filtered_df, x=x_col, y=y_col)
                elif chart_type == "Scatter Plot":
                    st.scatter_chart(filtered_df, x=x_col, y=y_col)
                elif chart_type == "Area Chart":
                    st.area_chart(filtered_df, x=x_col, y=y_col)

                st.caption(f"Showing **{len(filtered_df)}** of **{len(df)}** total rows.")

    except Exception as e:
        st.error(f"Error reading the Excel file: {e}")
else:
    st.info("👆 Please upload an Excel file to get started.")
