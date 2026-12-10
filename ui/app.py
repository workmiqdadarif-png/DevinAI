"""Streamlit UI for the Employee Management API."""

import httpx
import streamlit as st

DEPARTMENTS = [
    "engineering",
    "product",
    "design",
    "hr",
    "finance",
    "sales",
    "marketing",
]

st.set_page_config(page_title="Employee Management", page_icon="👥", layout="wide")
st.title("Employee Management")

api_url = st.sidebar.text_input("API URL", value="http://localhost:8000").rstrip("/")
client = httpx.Client(base_url=api_url, timeout=10.0)


def api_error(response: httpx.Response) -> None:
    try:
        detail = response.json().get("detail", response.text)
    except ValueError:
        detail = response.text
    st.error(f"{response.status_code}: {detail}")


def fetch_employees(department: str | None = None) -> list[dict]:
    params = {"department": department} if department else None
    try:
        response = client.get("/employees", params=params)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as exc:
        st.error(f"Could not reach API at {api_url}: {exc}")
        return []


def employee_form(employee: dict | None = None, key_prefix: str = ""):
    emp = employee or {}
    name = st.text_input("Name", value=emp.get("name", ""), key=f"{key_prefix}name")
    email = st.text_input(
        "Email", value=emp.get("email", ""), key=f"{key_prefix}email"
    )
    department = st.selectbox(
        "Department",
        DEPARTMENTS,
        index=DEPARTMENTS.index(emp["department"])
        if emp.get("department") in DEPARTMENTS
        else 0,
        key=f"{key_prefix}department",
    )
    role = st.text_input("Role", value=emp.get("role", ""), key=f"{key_prefix}role")
    salary = st.number_input(
        "Salary",
        min_value=0.0,
        value=float(emp.get("salary", 0.0)),
        step=1000.0,
        key=f"{key_prefix}salary",
    )
    return {
        "name": name,
        "email": email,
        "department": department,
        "role": role,
        "salary": salary,
    }


tab_list, tab_add, tab_edit = st.tabs(["Employees", "Add employee", "Edit / Delete"])

with tab_list:
    col1, col2 = st.columns([1, 4])
    department_filter = col1.selectbox(
        "Filter by department", ["All"] + DEPARTMENTS
    )
    if col2.button("Refresh"):
        st.rerun()

    employees = fetch_employees(
        None if department_filter == "All" else department_filter
    )
    if employees:
        st.dataframe(
            employees,
            column_config={
                "id": "ID",
                "name": "Name",
                "email": "Email",
                "department": "Department",
                "role": "Role",
                "salary": st.column_config.NumberColumn("Salary", format="$%d"),
            },
            use_container_width=True,
            hide_index=True,
        )
        st.caption(f"{len(employees)} employee(s)")
    else:
        st.info("No employees found.")

with tab_add:
    st.subheader("Add a new employee")
    with st.form("add_employee"):
        payload = employee_form(key_prefix="add_")
        if st.form_submit_button("Add employee"):
            response = client.post("/employees", json=payload)
            if response.status_code == 201:
                st.success(f"Created employee #{response.json()['id']}")
            else:
                api_error(response)

with tab_edit:
    employees = fetch_employees()
    if not employees:
        st.info("No employees to edit.")
    else:
        options = {f"#{e['id']} — {e['name']}": e for e in employees}
        selected = st.selectbox("Select an employee", list(options))
        employee = options[selected]

        st.subheader("Update employee")
        with st.form("edit_employee"):
            payload = employee_form(employee, key_prefix="edit_")
            if st.form_submit_button("Save changes"):
                response = client.put(f"/employees/{employee['id']}", json=payload)
                if response.status_code == 200:
                    st.success(f"Updated employee #{employee['id']}")
                else:
                    api_error(response)

        st.subheader("Delete employee")
        if st.button(f"Delete {employee['name']}", type="primary"):
            response = client.delete(f"/employees/{employee['id']}")
            if response.status_code == 204:
                st.success(f"Deleted employee #{employee['id']}")
                st.rerun()
            else:
                api_error(response)
