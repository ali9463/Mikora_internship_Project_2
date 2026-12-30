# Mikora Internship Project 2

## Pandas Analytics Dashboard

**Mikora Solutions | Internship Project 02**

A full-stack Pandas Analytics Dashboard developed as the second project of my internship at **Mikora Solutions**. This project focuses on learning and implementing Python Pandas for real-world data analysis, data cleaning, data manipulation, and visualization.

The application allows users to upload CSV datasets, execute Pandas operations, explore processed records, and visualize meaningful insights through an interactive analytics dashboard.

---

## Live Project

**Live Website:** [[Live Deployed Link](https://workspace-afeb.onrender.com/)]

**GitHub Repository:** [[Github Project Link](https://github.com/ali9463/Mikora_internship_Project_2)]

---

## Project Overview

The main objective of this project is to develop practical data analysis skills using Python Pandas and understand how data processing works in a real-world application.

Users can upload their own CSV files, inspect dataset information, apply data cleaning operations, filter records, and explore interactive charts and summaries.

The project follows a complete data analytics workflow, from raw data upload to cleaned datasets and visual insights.

## Technology Stack

### Frontend
- React.js
- Tailwind CSS
- Vite
- Recharts
- React Hot Toast

### Backend
- Python
- Django
- Django REST Framework
- Pandas
- NumPy

### Data Processing & Visualization
- CSV File Handling
- Data Cleaning
- Data Transformation
- Data Aggregation
- Interactive Charts and Graphs

---

## Pandas Learning & Implementation

This project covers the following Pandas concepts based on the Mikora Solutions Pandas Practice Guide.

### 1. Data Inspection & Understanding

- `head()` – Display the first five rows.
- `tail()` – Display the last five rows.
- `sample()` – Display random records.
- `shape` – Get dataset dimensions.
- `columns` – Display column names.
- `info()` – Understand data types and non-null values.
- `describe()` – Generate statistical summaries.
- `value_counts()` – Count unique values in a column.

### 2. Data Cleaning & Preprocessing

- `isnull().sum()` – Identify missing values.
- `duplicated().sum()` – Identify duplicate records.
- `drop_duplicates()` – Remove duplicate rows.
- `fillna()` – Handle missing values.
- `dropna()` – Review the impact of removing missing records.
- `astype()` – Convert column data types.
- `rename()` – Rename dataset columns.
- `to_datetime()` – Convert date columns into datetime format.

### 3. Data Selection & Filtering

- Selecting individual columns.
- Selecting multiple columns.
- `loc[]` – Label-based data selection.
- `iloc[]` – Position-based data selection.
- Conditional filtering.
- Filtering with multiple conditions.
- `isin()` – Filter records using multiple values.
- `sort_values()` – Sort records in ascending or descending order.

### 4. Data Analysis & Statistical Operations

- `sum()` – Calculate total values.
- `mean()` – Calculate average values.
- `max()` – Find maximum values.
- `min()` – Find minimum values.
- `count()` – Count non-null records.
- `groupby()` – Group records based on categories.
- `agg()` – Perform multiple aggregation operations.

### 5. Data Export

- Export cleaned datasets using `to_csv()`.
- Preserve the original uploaded CSV file.
- Save processed data as a separate cleaned CSV file.

---

## Dashboard Features

- CSV file upload with dataset preview.
- Automatic column detection and data type information.
- Pandas execution report.
- Data cleaning and preprocessing.
- Search across all dataset columns.
- Region and category filters.
- Interactive data table with pagination.
- CSV export functionality.
- Dynamic summary cards and analytics.
- Sales by Region.
- Sales by Category.
- Profit by Sub-Category.
- Monthly Sales Analysis.
- Filter-aware charts and summaries.
- Responsive user interface.
- Toast notifications for user feedback.

---

## How to Run the Project Locally

Follow these steps to run the backend and frontend on your local machine.

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_LINK
```

Navigate to the project folder:

```bash
cd Mikora_internship_Project_2
```

### Step 2: Run the Backend (Django)

Open a terminal and navigate to the backend folder:

```bash
cd backend
```

Create a Python virtual environment:

```bash
py -m venv .venv
```

Activate the virtual environment.

**Windows:**

```bash
.venv\Scripts\activate
```

Install the required Python packages:

```bash
pip install -r requirements.txt
```

Run database migrations:

```bash
py manage.py migrate
```

Start the Django development server:

```bash
py manage.py runserver 8000
```

Backend URL:

```text
http://127.0.0.1:8000/
```

### Step 3: Run the Frontend (React)

Keep the backend terminal running.

Open a **new terminal** and navigate to the frontend folder:

```bash
cd frontend
```

Install Node.js dependencies:

```bash
npm install
```

Start the React development server:

```bash
npm run dev
```

Frontend URL:

```text
http://localhost:5173/
```

### Step 4: Access the Application

Open the frontend URL in your browser:

[**http://localhost:5173/**](http://localhost:5173/)

Make sure both the Django backend and React frontend servers are running simultaneously.

---

## Project Workflow

1. Upload a CSV dataset.
2. Preview the uploaded dataset and detected columns.
3. Review the available rows.
4. Click the Apply Pandas button.
5. Execute the applicable Pandas operations.
6. Explore cleaned and processed records.
7. Search and filter dataset information.
8. View dynamic analytics, summaries, charts, and graphs.
9. Download the cleaned CSV file.

---

## Learning Objectives – AI Engineer Journey

This project contributes to my learning journey towards becoming an AI Engineer.

Through this project, I am developing practical knowledge of:

- Python programming for data analysis.
- Pandas for data manipulation and preprocessing.
- NumPy for numerical computing.
- Data cleaning and handling missing values.
- Exploratory Data Analysis (EDA).
- Statistical analysis and aggregation.
- Understanding structured datasets.
- Preparing datasets for Machine Learning.
- Building backend APIs for data processing.
- Connecting Python-based data processing with React applications.
- Visualizing data insights through interactive dashboards.

### Why Pandas Matters for AI Engineering

Data is one of the most important foundations of Artificial Intelligence and Machine Learning. Before training a machine learning model, datasets often require inspection, cleaning, transformation, and preprocessing.

Pandas helps perform these tasks efficiently and makes raw data more suitable for further analysis and machine learning workflows.

---

## Internship Information

**Organization:** Mikora Solutions

**Program:** Internship

**Project:** Project 02

**Project Title:** Pandas Analytics Dashboard

**Learning Focus:** Python Pandas, Data Analysis, Data Cleaning, Data Preprocessing, and Data Visualization.

---

## Future Improvements

- Machine Learning model integration.
- Advanced exploratory data analysis.
- More interactive visualizations.
- Support for additional dataset formats.
- User authentication and dataset management.
- AI-powered data insights and automated analysis.

---

## Acknowledgement

I would like to thank **Mikora Solutions** for providing me with the opportunity to work on this internship project.

This project has helped me strengthen my practical understanding of Pandas, data analysis, preprocessing, and full-stack application development.

**Learning by Building. Growing Towards AI Engineering.**

---

**Mikora Solutions | Internship Project 2 | Pandas Analytics Dashboard**
**Owner: Ali Muhammad**
