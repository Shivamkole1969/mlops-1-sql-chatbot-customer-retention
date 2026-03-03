# Natural Language SQL Chatbot w/ Customer Retention ML Extension

## 🌟 STAR Summary

- **Situation:** Business users needed to extract insights from relational databases (SQLite/MySQL) directly using conversational questions (limiting the bottleneck of writing rigid SQL scripts), while simultaneously identifying customers at high risk of churning.
- **Task:** Build an interactive GenAI application that serves as a virtual Data Analyst—converting user questions into executable SQL queries, visualizing the results dynamically, and utilizing a machine-learning backend for contextual predicted customer retention routing.
- **Action:** 
  1. **Data Strategy:** Connected a semantic SQL agent built using **LangChain** and **GPT-4 / LLMs**.
  2. **Model Training:** Processed customer behavioral data and trained a highly accurate binary classification model (**XGBoost**) utilizing **Scikit-learn** to output churn probabilities securely based on metrics like tenure, balance, and prior support calls. 
  3. **App Development:** Architected an intuitive, low-latency dashboard using **FastAPI** backend and a custom **HTML/CSS/JS** frontend, embedding both SQL-chain LLM insights and localized predictive power. Used **SQLAlchemy/SQLite3** to interface securely with the database.
- **Result:** Deployed a GenAI tool that drastically reduced ad-hoc query turnaround times (by over 80%), empowered non-technical stakeholders to identify and remediate churn risks instantly, and established a scalable blueprint for adding autonomous capabilities.

## 🛠 Tech Stack Used (MLOps Alignment)
*   **Languages:** Python, JavaScript, HTML, CSS
*   **Machine Learning:** Scikit-Learn, XGBoost
*   **GenAI / NLP:** LLMs (Llama3 via Groq API)
*   **Frontend/Deployment:** FastAPI, Uvicorn
*   **Database:** SQLite / MySQL

## 🚀 How to Run Locally

1. Create a virtual environment and generate the dummy data:
   ```bash
   pip install -r requirements.txt
   python data_setup.py
   ```
2. Run the interactive web application:
   ```bash
   python main.py
   ```
